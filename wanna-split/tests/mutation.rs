//! Mutations belong to one operation only when its inputs and effects stay visible.
use wanna_split::splits::planner::{analyze, render, Style};

const OPTIONS: &str = "def connect(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                wanted = types[field].__name__
                actual = type(entry).__name__
                detail = f'{field}: {wanted} != {actual}'
                raise ValueError(detail)
            if isinstance(entry, bytes):
                settings[field] = entry.hex()
        if 'token' in settings:
            token = settings.pop('token')
            settings['header'] = encode(token)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)
";

#[test]
fn move_validation_and_rewrites_instead_of_just_the_error_text() {
    let found = analyze(OPTIONS, 1).unwrap();
    let [op] = found[0].plans[0].as_slice() else {
        panic!("{found:?}");
    };
    assert_eq!((op.start, op.end), (3, 16));
    assert_eq!(op.inputs, ["settings"]);
    assert_eq!(op.mutates, ["settings"]);
    assert!(op.outputs.is_empty() && op.children.is_empty());
    for style in [
        Style::Ranges,
        Style::Caller,
        Style::Deep,
        Style::Review,
        Style::Outline,
    ] {
        assert!(render(&found, style).contains("Pass settings directly"));
    }
    let json = serde_json::to_value(&found).unwrap();
    assert_eq!(json[0]["plans"][0][0]["mutates"][0], "settings");
}
