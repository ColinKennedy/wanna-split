//! Break source text into the words a person would say out loud.

/// Split an identifier such as `getURLFor_user2` into `get`, `url`, `for`, `user2`.
#[must_use]
pub fn split_identifier(identifier: &str) -> Vec<String> {
    identifier
        .split(|character: char| !character.is_alphanumeric())
        .flat_map(split_camel_case)
        .collect()
}

/// Split the text of a string, ignoring escape sequences such as `\n`.
#[must_use]
pub fn split_text(text: &str) -> Vec<String> {
    split_identifier(&without_escapes(text))
}

/// Get the text inside of a string literal, without its prefix and quotes.
#[must_use]
pub fn strip_quotes(literal: &str) -> &str {
    literal
        .trim_start_matches(|character: char| character.is_ascii_alphabetic())
        .trim_matches(['"', '\''])
}

fn split_camel_case(chunk: &str) -> Vec<String> {
    let characters: Vec<char> = chunk.chars().collect();
    let mut words = Vec::new();
    let mut word = String::new();

    for (index, &character) in characters.iter().enumerate() {
        if starts_word(&characters, index) && !word.is_empty() {
            words.push(std::mem::take(&mut word));
        }

        word.extend(character.to_lowercase());
    }

    if !word.is_empty() {
        words.push(word);
    }

    words
}

/// Check for the `B` in `fooBar`, and for the `R` in `HTTPResponse`.
fn starts_word(characters: &[char], index: usize) -> bool {
    if index == 0 || !characters[index].is_uppercase() {
        return false;
    }

    let follows_acronym = characters[index - 1].is_uppercase();
    let begins_lowercase = characters
        .get(index + 1)
        .is_some_and(|next| next.is_lowercase());

    !follows_acronym || begins_lowercase
}

fn without_escapes(text: &str) -> String {
    let mut output = String::new();
    let mut characters = text.chars();

    while let Some(character) = characters.next() {
        if character == '\\' {
            characters.next();
            output.push(' ');
        } else {
            output.push(character);
        }
    }

    output
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn splits_every_naming_style() {
        let cases = [
            ("_get_foo_bar", "get foo bar"),
            ("getFooBar", "get foo bar"),
            ("GetFooBar", "get foo bar"),
            ("GET_FOO_BAR", "get foo bar"),
            ("HTTPResponse", "http response"),
            ("getURLForID", "get url for id"),
            ("__init__", "init"),
            ("sha256Hash", "sha256 hash"),
            ("_", ""),
        ];

        for (identifier, expected) in cases {
            assert_eq!(split_identifier(identifier).join(" "), expected);
        }
    }

    #[test]
    fn reads_only_the_words_of_a_string() {
        assert_eq!(strip_quotes("rb'''fizz buzz'''"), "fizz buzz");
        assert_eq!(
            split_text(r#"No "{name}".\nStop"#).join(" "),
            "no name stop"
        );
    }
}
