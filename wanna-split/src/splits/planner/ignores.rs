//! Attach ignore comments to statements in the function that owns them.
use ruff_python_ast::{
    statement_visitor::{self, StatementVisitor},
    token::{Token, TokenKind},
    ModModule, Stmt, StmtFunctionDef,
};
use ruff_python_parser::Parsed;
use ruff_text_size::{Ranged, TextSize};

#[derive(Default)]
pub(super) struct Ignores<'a>(Vec<Directive<'a>>);

struct Directive<'a> {
    line: usize,
    rules: &'a str,
    target: Option<TextSize>,
    owner: Option<TextSize>,
    first: usize,
    last: usize,
}

/// Return an empty selector for malformed directives so the CLI can report
/// the line. A bare ignore is explicit, unlike a missing closing bracket.
fn rules(comment: &str) -> Option<&str> {
    let text = comment.strip_prefix('#')?.trim_start();
    let rest = text.strip_prefix("wanna-split:")?.trim_start();
    let list = rest.strip_prefix("ignore")?.trim_start();
    let list = list.split('#').next()?.trim_end();
    if list.is_empty() {
        return Some("ALL");
    }
    let inner = list.strip_prefix('[').and_then(|s| s.strip_suffix(']'));
    Some(
        inner
            .filter(|rules| rules.split(',').all(|s| !s.trim().is_empty()))
            .unwrap_or_default(),
    )
}

/// A standalone comment belongs to the very next line, at the same indent.
/// An inline comment belongs to the preceding token, even at the end of a def.
fn anchor(source: &str, tokens: &[Token], index: usize) -> Option<usize> {
    let comment = tokens[index];
    let prefix = source[..comment.start().to_usize()].rsplit('\n').next()?;
    if !prefix.trim().is_empty() {
        return index.checked_sub(1);
    }
    let (next, token) = tokens.iter().enumerate().skip(index + 1).find(|(_, t)| {
        !matches!(t.kind(), TokenKind::Indent | TokenKind::Dedent) && !t.kind().is_trivia()
    })?;
    let gap = &source[comment.end().to_usize()..token.start().to_usize()];
    (gap.strip_prefix('\r').unwrap_or(gap).strip_prefix('\n')? == prefix).then_some(next)
}

/// Follow the logical line through any continuations. If it introduces a
/// suite, stop at that suite's dedent, before a sibling else or except.
fn block_end(tokens: &[Token]) -> TextSize {
    let mut code = tokens.iter().filter(|t| !t.kind().is_trivia());
    let Some(newline) = code.find(|t| t.kind() == TokenKind::Newline) else {
        return tokens[0].end();
    };
    let mut last = newline.start();
    if code.next().is_some_and(|t| t.kind() == TokenKind::Indent) {
        let mut depth = 1;
        for token in code {
            match token.kind() {
                TokenKind::Indent => depth += 1,
                TokenKind::Dedent if depth == 1 => break,
                TokenKind::Dedent => depth -= 1,
                TokenKind::Newline => last = token.start(),
                _ => {}
            }
        }
    }
    last
}

impl<'a> Ignores<'a> {
    pub(super) fn new(source: &'a str, parsed: &Parsed<ModModule>, newlines: &[usize]) -> Self {
        let mut ignores = Self::default();
        let line = |offset: TextSize| newlines.partition_point(|&pos| pos < offset.to_usize()) + 1;
        let tokens = parsed.tokens();
        for (index, token) in tokens.iter().enumerate() {
            if token.kind() != TokenKind::Comment {
                continue;
            }
            let Some(rules) = rules(&source[token.range()]) else {
                continue;
            };
            let at = anchor(source, tokens, index);
            ignores.0.push(Directive {
                line: line(token.start()),
                rules,
                target: at.map(|i| tokens[i].start()),
                owner: None,
                first: at.map_or(0, |i| line(tokens[i].start())),
                last: at.map_or(0, |i| line(block_end(&tokens[i..]))),
            });
        }
        if !ignores.0.is_empty() {
            ignores.visit_body(&parsed.syntax().body);
        }
        ignores
    }

    pub(super) fn selectors(&self) -> impl Iterator<Item = (usize, &'a str)> + '_ {
        self.0
            .iter()
            .flat_map(|d| d.rules.split(',').map(move |rule| (d.line, rule.trim())))
    }

    pub(super) fn suppresses(
        &self,
        node: &StmtFunctionDef,
        start: usize,
        end: usize,
        matches: impl Fn(&str) -> bool,
    ) -> bool {
        self.0.iter().any(|d| {
            d.owner == Some(node.start())
                && d.first <= end
                && start <= d.last
                && !d.rules.is_empty()
                && d.rules.split(',').map(str::trim).any(&matches)
        })
    }
}

impl<'a> StatementVisitor<'a> for Ignores<'_> {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        if let Stmt::FunctionDef(node) = stmt {
            for d in &mut self.0 {
                if let Some(at) = d.target.filter(|&at| node.range().contains(at)) {
                    d.owner = Some(node.start());
                    if at < node.body[0].start() {
                        d.last = usize::MAX;
                    }
                }
            }
        }
        // A nested definition takes ownership of comments in its own range.
        statement_visitor::walk_stmt(self, stmt);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::functions::find_functions;
    use ruff_python_parser::parse_module;

    fn directives<'a>(source: &'a str, parsed: &Parsed<ModModule>) -> Ignores<'a> {
        let newlines = source
            .match_indices('\n')
            .map(|(i, _)| i)
            .collect::<Vec<_>>();
        Ignores::new(source, parsed, &newlines)
    }

    fn ignored(source: &str, name: &str, start: usize, end: usize, rule: &str) -> bool {
        let parsed = parse_module(source).unwrap();
        let ignores = directives(source, &parsed);
        let functions = find_functions(&parsed.syntax().body);
        let function = functions.iter().find(|f| f.name == name).unwrap();
        ignores.suppresses(function.node, start, end, |s| s == "ALL" || s == rule)
    }

    #[test]
    fn trailing_comments_and_standalone_directives_cover_only_their_work() {
        let source = "def build():
    first = read()
    part = parse(first)  # wanna-split: ignore[WS201, WS204]  # Keep this with the caller
    middle = update(part)
    # wanna-split: ignore[WS202]
    total = count(middle)
    return describe(total)
";
        for text in [source.to_owned(), source.replace('\n', "\r\n")] {
            assert!(ignored(&text, "build", 2, 4, "WS201"));
            assert!(ignored(&text, "build", 2, 4, "WS204"));
            assert!(!ignored(&text, "build", 2, 4, "WS202"));
            assert!(ignored(&text, "build", 6, 7, "WS202"));
            assert!(!ignored(&text, "build", 6, 7, "WS201"));
            assert!(!ignored(&text, "build", 4, 4, "WS204"));
        }
    }

    #[test]
    fn a_header_comment_stays_with_its_suite_even_if_the_loop_body_is_nested() {
        let source = "def visit(items):
    if (
        items
    ):  # wanna-split: ignore[WS204]
        for item in items:
            if item.ready:
                visit_item(item)
        commit()
    else:
        empty()
    finish()
";
        assert!(ignored(source, "visit", 2, 10, "WS204"));
        assert!(ignored(source, "visit", 6, 7, "WS204"));
        assert!(ignored(source, "visit", 8, 8, "WS204"));
        assert!(!ignored(source, "visit", 10, 10, "WS204"));
        assert!(!ignored(source, "visit", 11, 11, "WS204"));
    }

    #[test]
    fn a_comment_before_a_loop_also_covers_its_body() {
        let source = "def batch(items):
    # wanna-split: ignore
    for item in items:
        first = convert(item)
        save(first)
    finish()";
        assert!(ignored(source, "batch", 4, 5, "WS201"));
        assert!(!ignored(source, "batch", 6, 6, "WS201"));
    }

    #[test]
    fn definitions_own_their_headers_and_decorators() {
        for definition in [
            "def read(path):  # wanna-split: ignore[WS201]",
            "async def read(  # wanna-split: ignore[WS201]\n    path,\n):",
            "def read(\n    path,\n):  # wanna-split: ignore[WS201]",
            "# wanna-split: ignore[WS201]\n@cached\ndef read(path):",
            "@cached  # wanna-split: ignore[WS201]\ndef read(path):",
            "@cached\n# wanna-split: ignore[WS201]\ndef read(path):",
        ] {
            let source = format!("{definition}\n    value = fetch(path)\n    return value\n");
            let end = source.lines().count();
            assert!(ignored(&source, "read", end, end, "WS201"), "{source}");
            assert!(!ignored(&source, "read", end, end, "WS202"));
        }
    }

    #[test]
    fn nested_definitions_are_independent_even_if_the_outer_operation_includes_one() {
        let source = "def render():  # wanna-split: ignore[WS201]
    aliases = load()
    def resolve(key):  # wanna-split: ignore[WS204]
        return aliases[key]
    return apply_all(resolve)
";
        assert!(ignored(source, "render", 2, 5, "WS201"));
        assert!(!ignored(source, "render", 2, 5, "WS204"));
        assert!(ignored(source, "render.resolve", 4, 4, "WS204"));
        assert!(!ignored(source, "render.resolve", 4, 4, "WS201"));
    }

    #[test]
    fn strings_and_explanations_are_not_directives() {
        let source = "def read():
    text = '# wanna-split: ignore[WS201]'
    doc = '''
    # wanna-split: ignore
    '''
    # To suppress this: # wanna-split: ignore
    return text, doc
";
        let parsed = parse_module(source).unwrap();
        assert_eq!(directives(source, &parsed).selectors().count(), 0);
    }

    #[test]
    fn validation_keeps_physical_lines_even_when_a_directive_has_no_target() {
        let source = "# wanna-split: ignore[ WS201 , WS204 ]

def batch():
    # wanna-split: ignore[]
    first = fetch()
    # wanna-split: ignore[WS201
    last = process(first)
    return last
# wanna-split: ignore[unknown]
";
        let parsed = parse_module(source).unwrap();
        assert_eq!(
            directives(source, &parsed).selectors().collect::<Vec<_>>(),
            [(1, "WS201"), (1, "WS204"), (4, ""), (6, ""), (9, "unknown")]
        );
        assert!(!ignored(source, "batch", 5, 8, "WS201"));
    }
}
