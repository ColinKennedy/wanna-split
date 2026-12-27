//! Turn Python tokens into the words a person would say out loud.

use ruff_python_ast::token::{Token, TokenKind};
use ruff_text_size::{Ranged, TextRange};

use crate::weights::Part;
use crate::words;

/// One spoken word and the source code it came from.
#[derive(Debug, Clone)]
pub struct SpokenWord {
    /// The lowercase word.
    pub text: String,
    /// What kind of word this is.
    pub part: Part,
    /// The token that the word belongs to.
    pub range: TextRange,
}

/// Read `tokens` out loud, skipping over every range in `silent`.
///
/// Punctuation such as `(`, `.` and `=` makes no sound. Comments are not read.
#[must_use]
pub fn read_aloud(source: &str, tokens: &[Token], silent: &[TextRange]) -> Vec<SpokenWord> {
    let mut spoken = Vec::new();
    let mut previous = TokenKind::Newline;

    for token in tokens {
        let range = token.range();

        if silent.iter().any(|quiet| quiet.contains_range(range)) {
            continue;
        }

        if let Some(part) = classify(token.kind(), previous) {
            let words = say(token.kind(), part, &source[range]);
            spoken.extend(
                words
                    .into_iter()
                    .map(|text| SpokenWord { text, part, range }),
            );
        }

        if !token.kind().is_trivia() {
            previous = token.kind();
        }
    }

    spoken
}

/// Decide what kind of word a token is. The result is empty if it is silent.
fn classify(kind: TokenKind, previous: TokenKind) -> Option<Part> {
    match kind {
        TokenKind::Int | TokenKind::Float | TokenKind::Complex => Some(Part::Numbers),
        TokenKind::String | TokenKind::FStringMiddle | TokenKind::TStringMiddle => {
            Some(Part::Strings)
        }
        TokenKind::Name => Some(Part::Names),
        _ if kind.is_keyword() => Some(Part::Keywords),
        // `a * b` is "a times b" but the star in `*args` is silent.
        _ if is_operand_end(previous) && say_operator(kind).is_some() => Some(Part::Operators),
        _ => None,
    }
}

fn say(kind: TokenKind, part: Part, text: &str) -> Vec<String> {
    match part {
        Part::Numbers => vec![text.to_string()],
        Part::Strings if kind == TokenKind::String => words::split_text(words::strip_quotes(text)),
        Part::Strings => words::split_text(text),
        Part::Operators => say_operator(kind).map(String::from).into_iter().collect(),
        _ => words::split_identifier(text),
    }
}

fn is_operand_end(kind: TokenKind) -> bool {
    matches!(
        kind,
        TokenKind::Name
            | TokenKind::Int
            | TokenKind::Float
            | TokenKind::Complex
            | TokenKind::String
            | TokenKind::FStringEnd
            | TokenKind::TStringEnd
            | TokenKind::Rpar
            | TokenKind::Rsqb
            | TokenKind::Rbrace
            | TokenKind::True
            | TokenKind::False
            | TokenKind::None
    )
}

fn say_operator(kind: TokenKind) -> Option<&'static str> {
    let word = match kind {
        TokenKind::Plus | TokenKind::PlusEqual => "plus",
        TokenKind::Minus | TokenKind::MinusEqual => "minus",
        TokenKind::Star | TokenKind::StarEqual => "times",
        TokenKind::Slash
        | TokenKind::SlashEqual
        | TokenKind::DoubleSlash
        | TokenKind::DoubleSlashEqual => "over",
        TokenKind::Percent | TokenKind::PercentEqual => "modulo",
        TokenKind::DoubleStar | TokenKind::DoubleStarEqual => "power",
        TokenKind::At | TokenKind::AtEqual => "matmul",
        TokenKind::Vbar | TokenKind::VbarEqual => "or",
        TokenKind::Amper | TokenKind::AmperEqual => "and",
        TokenKind::CircumFlex | TokenKind::CircumflexEqual => "xor",
        TokenKind::LeftShift | TokenKind::LeftShiftEqual => "left",
        TokenKind::RightShift | TokenKind::RightShiftEqual => "right",
        TokenKind::EqEqual => "equals",
        TokenKind::NotEqual => "unequal",
        TokenKind::Less | TokenKind::LessEqual => "below",
        TokenKind::Greater | TokenKind::GreaterEqual => "above",
        _ => return None,
    };

    Some(word)
}
