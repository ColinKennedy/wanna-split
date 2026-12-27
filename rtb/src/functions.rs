//! Find every Python function in a module.

use ruff_python_ast::helpers::is_docstring_stmt;
use ruff_python_ast::visitor::{self, Visitor};
use ruff_python_ast::{Alias, Arguments, Expr, ExprAttribute, Parameter, Stmt, StmtFunctionDef};
use ruff_text_size::{Ranged, TextRange};
use std::collections::HashSet;

/// A Python function and the parts of it that matter to a reader.
#[derive(Debug)]
pub struct Function<'a> {
    /// The dotted name, such as `MyClass.run`.
    pub name: String,
    /// The parsed function.
    pub node: &'a StmtFunctionDef,
    /// The docstrings of this function and anything defined inside of it.
    pub docstrings: Vec<TextRange>,
    /// Call arguments that only pass a value along, such as `force=force`.
    pub plain_arguments: Vec<TextRange>,
    /// The `os.path.` in `os.path.join`, for anything that the file imports.
    pub import_namespaces: Vec<TextRange>,
    /// The `force` in `copy(path, force=True)`.
    pub argument_names: Vec<TextRange>,
    /// Every type annotation.
    pub annotations: Vec<TextRange>,
}

/// Get every function in `body`, including methods and nested functions.
#[must_use]
pub fn find_functions(body: &[Stmt]) -> Vec<Function<'_>> {
    let mut finder = FunctionFinder {
        imports: find_imports(body),
        ..FunctionFinder::default()
    };
    finder.visit_body(body);

    finder.functions
}

/// Get the statements of `body` which come after its docstring, if it has one.
#[must_use]
pub fn skip_docstring(body: &[Stmt]) -> &[Stmt] {
    match body.split_first() {
        Some((first, rest)) if is_docstring_stmt(first) => rest,
        _ => body,
    }
}

/// Get every name that an `import` statement anywhere in `body` creates.
fn find_imports(body: &[Stmt]) -> HashSet<String> {
    let mut finder = ImportFinder::default();
    finder.visit_body(body);

    finder.names
}

#[derive(Default)]
struct ImportFinder {
    names: HashSet<String>,
}

impl<'a> Visitor<'a> for ImportFinder {
    fn visit_alias(&mut self, alias: &'a Alias) {
        self.names.insert(imported_name(alias).to_string());
    }
}

/// Get the variable that an import creates. `import os.path` creates `os`.
#[must_use]
pub fn imported_name(alias: &Alias) -> &str {
    let name = alias.asname.as_ref().unwrap_or(&alias.name);

    name.split('.').next().unwrap_or_default()
}

#[derive(Default)]
struct FunctionFinder<'a> {
    imports: HashSet<String>,
    parents: Vec<&'a str>,
    functions: Vec<Function<'a>>,
}

impl<'a> FunctionFinder<'a> {
    fn add(&mut self, node: &'a StmtFunctionDef) {
        let mut details = DetailFinder::default();
        details.visit_function(node);
        let import_namespaces = details.find_import_namespaces(&self.imports);

        self.functions.push(Function {
            name: self.parents.join("."),
            node,
            docstrings: details.docstrings,
            plain_arguments: details.plain_arguments,
            import_namespaces,
            argument_names: details.argument_names,
            annotations: details.annotations,
        });
    }
}

impl<'a> Visitor<'a> for FunctionFinder<'a> {
    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        let name = match stmt {
            Stmt::FunctionDef(node) => node.name.as_str(),
            Stmt::ClassDef(node) => node.name.as_str(),
            _ => return visitor::walk_stmt(self, stmt),
        };

        self.parents.push(name);

        if let Stmt::FunctionDef(node) = stmt {
            self.add(node);
        }

        visitor::walk_stmt(self, stmt);
        self.parents.pop();
    }
}

#[derive(Default)]
struct DetailFinder<'a> {
    docstrings: Vec<TextRange>,
    plain_arguments: Vec<TextRange>,
    argument_names: Vec<TextRange>,
    annotations: Vec<TextRange>,
    /// The variables that the function makes, which may replace an import.
    variables: HashSet<&'a str>,
    /// The first name of `os.path.join` and the text before `join`.
    namespaces: Vec<(&'a str, TextRange)>,
}

impl<'a> DetailFinder<'a> {
    fn visit_function(&mut self, node: &'a StmtFunctionDef) {
        self.visit_docstring(&node.body);

        for decorator in &node.decorator_list {
            self.visit_decorator(decorator);
        }

        self.visit_parameters(&node.parameters);

        if let Some(returns) = &node.returns {
            self.visit_annotation(returns);
        }

        self.visit_body(&node.body);
    }

    fn find_import_namespaces(&self, imports: &HashSet<String>) -> Vec<TextRange> {
        self.namespaces
            .iter()
            .filter(|(name, _)| imports.contains(*name) && !self.variables.contains(name))
            .map(|(_, range)| *range)
            .collect()
    }

    fn visit_docstring(&mut self, body: &[Stmt]) {
        if let Some(first) = body.first().filter(|first| is_docstring_stmt(first)) {
            self.docstrings.push(first.range());
        }
    }
}

impl<'a> Visitor<'a> for DetailFinder<'a> {
    fn visit_expr(&mut self, expr: &'a Expr) {
        match expr {
            Expr::Name(name) if name.ctx.is_store() => {
                self.variables.insert(name.id.as_str());
            }
            Expr::Attribute(attribute) => self.namespaces.extend(find_namespace(attribute)),
            _ => {}
        }

        visitor::walk_expr(self, expr);
    }

    fn visit_parameter(&mut self, parameter: &'a Parameter) {
        self.variables.insert(parameter.name.as_str());
        visitor::walk_parameter(self, parameter);
    }

    fn visit_annotation(&mut self, annotation: &'a Expr) {
        self.annotations.push(annotation.range());
        visitor::walk_annotation(self, annotation);
    }

    fn visit_stmt(&mut self, stmt: &'a Stmt) {
        match stmt {
            Stmt::FunctionDef(node) => self.visit_docstring(&node.body),
            Stmt::ClassDef(node) => self.visit_docstring(&node.body),
            _ => {}
        }

        visitor::walk_stmt(self, stmt);
    }

    fn visit_arguments(&mut self, arguments: &'a Arguments) {
        let positional = arguments.args.iter().filter(|value| is_plain(value));
        let keywords = arguments
            .keywords
            .iter()
            .filter(|keyword| is_plain(&keyword.value));

        let names = arguments
            .keywords
            .iter()
            .filter_map(|keyword| keyword.arg.as_ref());

        self.argument_names.extend(names.map(Ranged::range));
        self.plain_arguments.extend(positional.map(Ranged::range));
        self.plain_arguments.extend(keywords.map(Ranged::range));

        visitor::walk_arguments(self, arguments);
    }
}

/// Get the first name of `os.path.join`, and the range of `os.path.`.
fn find_namespace(attribute: &ExprAttribute) -> Option<(&str, TextRange)> {
    let mut first = attribute.value.as_ref();

    while let Expr::Attribute(inner) = first {
        first = inner.value.as_ref();
    }

    let name = first.as_name_expr()?;
    let range = TextRange::new(attribute.range().start(), attribute.attr.range().start());

    Some((name.id.as_str(), range))
}

/// Check if `value` is only a name, a dotted name or a literal.
fn is_plain(value: &Expr) -> bool {
    match value {
        Expr::Attribute(attribute) => is_plain(&attribute.value),
        Expr::Starred(starred) => is_plain(&starred.value),
        Expr::UnaryOp(operation) => is_plain(&operation.operand),
        _ => value.is_name_expr() || value.is_literal_expr(),
    }
}
