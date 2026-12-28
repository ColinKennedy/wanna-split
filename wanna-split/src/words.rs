//! Identify words in Python names for the data-flow analysis.

/// Split an identifier such as `getURLFor_user2` into `get`, `url`, `for`, `user2`.
#[must_use]
pub fn split_identifier(identifier: &str) -> Vec<String> {
    identifier
        .split(|character: char| !character.is_alphanumeric())
        .flat_map(split_camel_case)
        .collect()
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
}
