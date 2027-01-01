//! Functions with one line in the middle of a block that could move. They are in
//! `tests/good`, in the topics that start with `reordering_`.
//!
//! The sources were written, or picked, before anyone ran wanna-split on them.
//! Each `calls` is Python code that fills `CALLS` with functions to run. Every
//! list has a call that raises. Helpers log what they do with `log`.

macro_rules! example {
    ($topic:literal, $file:literal) => {
        include_str!(concat!(
            "../../../tests/good/reordering_",
            $topic,
            "/",
            $file,
            ".py"
        ))
    };
}

pub struct Scenario {
    pub name: &'static str,
    pub function: &'static str,
    pub source: &'static str,
    pub calls: &'static str,
    /// The local names left in the caller with `--allow-reordering`.
    pub left: &'static [&'static str],
    /// Those that are also left without it.
    pub gone: &'static [&'static str],
}

pub const LIST_MOVES_UP: Scenario = Scenario {
    name: "an empty list moves up",
    function: "import_orders",
    source: example!("an_empty_list_moves_up", "before"),
    calls: example!("an_empty_list_moves_up", "calls"),
    left: &["error", "failures", "order", "orders", "path", "store"],
    gone: &["rows", "text"],
};

pub const FLAG_MOVES_UP: Scenario = Scenario {
    name: "a flag moves up",
    function: "deploy",
    source: example!("a_flag_moves_up", "before"),
    calls: example!("a_flag_moves_up", "calls"),
    left: &["client", "has_failed", "image", "name", "server", "servers"],
    gone: &["region", "settings"],
};

pub const COPY_MOVES_UP: Scenario = Scenario {
    name: "a second name for a parameter moves up",
    function: "publish",
    source: example!("a_second_name_for_a_parameter_moves_up", "before"),
    calls: example!("a_second_name_for_a_parameter_moves_up", "calls"),
    left: &[
        "connection",
        "error",
        "host",
        "message",
        "original_host",
        "settings",
    ],
    gone: &["options", "password", "port", "timeout", "user"],
};

pub const COUNTER_MOVES_DOWN: Scenario = Scenario {
    name: "a counter moves down",
    function: "sync_folder",
    source: example!("a_counter_moves_down", "before"),
    calls: example!("a_counter_moves_down", "calls"),
    left: &["copied", "folder", "missing", "path", "remote"],
    gone: &["known", "wanted"],
};

pub const DEFAULT_MOVES_DOWN: Scenario = Scenario {
    name: "a default message moves down",
    function: "check_release",
    source: example!("a_default_message_moves_down", "before"),
    calls: example!("a_default_message_moves_down", "calls"),
    left: &["message", "repository", "summary", "tag"],
    gone: &["areas"],
};

pub const HTTPX: Scenario = Scenario {
    name: "httpx: get_environment_proxies",
    function: "get_environment_proxies",
    source: example!("httpx_get_environment_proxies", "before"),
    calls: example!("httpx_get_environment_proxies", "calls"),
    left: &["hostname", "mounts", "no_proxy_hosts"],
    gone: &["proxy_info", "scheme"],
};

pub const FONTTOOLS: Scenario = Scenario {
    name: "fontTools: _get_advance_metrics",
    function: "_get_advance_metrics",
    source: example!("fonttools_get_advance_metrics", "before"),
    calls: example!("fonttools_get_advance_metrics", "calls"),
    left: &[
        "advMetricses",
        "axisTags",
        "font",
        "glyph",
        "glyphOrder",
        "masterModel",
        "master_ttfs",
        "metricsTag",
        "tableFields",
        "tableTag",
        "vOrigDeltasAndSupports",
        "vOrigMetricses",
        "vOrigs",
        "vhAdvanceDeltasAndSupports",
    ],
    gone: &["sparse_advance", "vhAdvances"],
};

pub const PYTEST: Scenario = Scenario {
    name: "pytest: parse_known_and_unknown_args",
    function: "parse_known_and_unknown_args",
    source: example!("pytest_parse_known_and_unknown_args", "before"),
    calls: example!("pytest_parse_known_and_unknown_args", "calls"),
    left: &[
        "args",
        "namespace",
        "self",
        "strargs",
        "unknown",
        "unknown_flags",
    ],
    gone: &["arg", "file_or_dir"],
};

pub const POETRY: Scenario = Scenario {
    name: "Poetry: _sort_key",
    function: "_sort_key",
    source: example!("poetry_sort_key", "before"),
    calls: example!("poetry_sort_key", "calls"),
    left: &[
        "binary_preference",
        "build_tag",
        "has_allowed_hash",
        "link",
        "package",
        "pri",
        "self",
        "yank_value",
    ],
    gone: &["support_num", "wheel"],
};

/// Every scenario in which one line keeps a block from moving.
pub const BETTER: &[Scenario] = &[
    LIST_MOVES_UP,
    FLAG_MOVES_UP,
    COPY_MOVES_UP,
    COUNTER_MOVES_DOWN,
    DEFAULT_MOVES_DOWN,
    HTTPX,
    FONTTOOLS,
    PYTEST,
    POETRY,
];
