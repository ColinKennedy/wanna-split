//! Functions with one line in the middle of a block that could move.
//!
//! The sources were written, or picked, before anyone ran wanna-split on them.
//! Each `calls` is Python code that fills `CALLS` with functions to run. Every
//! list has a call that raises. Helpers log what they do with `log`.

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
    source: r#"
def import_orders(path, store):
    text = read_text(path)
    rows = parse_rows(text)
    failures = []
    header = rows[0]
    columns = {name: index for index, name in enumerate(header)}
    orders = []
    for row in rows[1:]:
        number = row[columns["number"]]
        amount = int(row[columns["amount"]])
        orders.append((number, amount))

    for order in orders:
        try:
            store.save(order)
        except ValueError as error:
            failures.append((order[0], str(error)))

    if failures:
        notify(path, failures)

    return len(orders) - len(failures)
"#,
    calls: r#"
TEXTS = {
    "good": "number,amount\na,1\nb,2",
    "refused": "number,amount\na,1\nb,-2",
    "broken": "number,amount\na,one",
}

def read_text(path):
    log("read", path)
    return TEXTS[path]

def parse_rows(text):
    log("parse", text)
    return [line.split(",") for line in text.splitlines()]

def notify(path, failures):
    log("notify", path, list(failures))

class Store:
    def save(self, order):
        log("save", order)
        if order[1] < 0:
            raise ValueError("negative")

CALLS = [lambda path=path: import_orders(path, Store()) for path in [*TEXTS, "missing"]]
"#,
    left: &["error", "failures", "order", "orders", "path", "store"],
    gone: &["rows", "text"],
};

pub const FLAG_MOVES_UP: Scenario = Scenario {
    name: "a flag moves up",
    function: "deploy",
    source: r#"
def deploy(name, servers, client):
    settings = client.load_settings(name)
    region = settings.get("region", "eu")
    has_failed = False
    base = settings["image"]
    tag = settings.get("tag") or "latest"
    image = f"{region}.example.org/{base}:{tag}"

    for server in servers:
        client.log(f"{server} gets {image}")
        if not client.start(server, image):
            has_failed = True
            client.log(f"{server} did not start")
            break
        client.log(f"{server} started")

    if has_failed:
        for server in servers:
            client.stop(server)
        client.log("stopped everything")
        return None

    client.finish(image)
    return image
"#,
    calls: r#"
class Client:
    def load_settings(self, name):
        log("load", name)
        return {"web": {"image": "web", "tag": "3"}, "job": {"image": "job"}, "odd": {}}[name]

    def log(self, text):
        log("log", text)

    def start(self, server, image):
        log("start", server, image)
        return server != "bad"

    def stop(self, server):
        log("stop", server)

    def finish(self, image):
        log("finish", image)

CALLS = [
    lambda: deploy("web", ["a", "b"], Client()),
    lambda: deploy("job", ["a", "bad", "c"], Client()),
    lambda: deploy("odd", ["a"], Client()),
    lambda: deploy("none", [], Client()),
]
"#,
    left: &["client", "has_failed", "image", "name", "server", "servers"],
    gone: &["region", "settings"],
};

/// The same situation as in `experiments/cases/publish-message`.
pub const COPY_MOVES_UP: Scenario = Scenario {
    name: "a second name for a parameter moves up",
    function: "publish",
    source: r#"
def publish(host, message, settings):
    options = {"client": "publisher"}
    user = settings.get("user")
    original_host = host
    if user:
        password = settings["password"]
        options["login"] = (user, password)
    timeout = settings.get("timeout", 30)
    options["timeout"] = timeout
    host, port = split_host(host)
    options["address"] = (host, port)

    connection = connect(options)
    try:
        connection.send(message)
    except OSError as error:
        report(original_host, error)
        return False
    finally:
        connection.close()

    report(original_host, None)
    return True
"#,
    calls: r#"
def split_host(host):
    log("split", host)
    name, port = host.split(":")
    return name, int(port)

def report(host, error):
    log("report", host, repr(error))

class Connection:
    def send(self, message):
        log("send", message)
        if message == "lost":
            raise OSError("gone")

    def close(self):
        log("close")

def connect(options):
    log("connect", dict(options))
    return Connection()

CALLS = [
    lambda: publish("a:1", "hello", {}),
    lambda: publish("a:1", "lost", {"user": "me", "password": "x", "timeout": 5}),
    lambda: publish("a:1", "hello", {"user": "me"}),
    lambda: publish("a", "hello", {}),
]
"#,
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
    source: r#"
def sync_folder(folder, remote):
    names = sorted(folder.list())
    wanted = {}
    for name in names:
        content = folder.read(name)
        wanted[name] = digest(content)
    known = remote.list()
    copied = 0
    missing = [name for name in wanted if known.get(name) != wanted[name]]

    for path in missing:
        remote.upload(path, folder.read(path))
        copied += 1
        if copied % 2 == 0:
            remote.flush()

    if copied:
        remote.flush()

    remote.log(f"copied {copied} files")
    return copied
"#,
    calls: r#"
def digest(content):
    log("digest", content)
    return len(content)

class Folder:
    def __init__(self, **files):
        self.files = files

    def list(self):
        log("list")
        return list(self.files)

    def read(self, name):
        log("read", name)
        return self.files[name]

class Remote:
    def list(self):
        log("list remote")
        return {"a": 1}

    def upload(self, path, content):
        log("upload", path, content)

    def flush(self):
        log("flush")

    def log(self, text):
        log("log", text)

CALLS = [
    lambda: sync_folder(Folder(b="22", a="1", c="333"), Remote()),
    lambda: sync_folder(Folder(a="1"), Remote()),
    lambda: sync_folder(Folder(a=None), Remote()),
]
"#,
    left: &["copied", "folder", "missing", "path", "remote"],
    gone: &["known", "wanted"],
};

pub const DEFAULT_MOVES_DOWN: Scenario = Scenario {
    name: "a default message moves down",
    function: "check_release",
    source: r#"
def check_release(tag, repository):
    commit = repository.find(tag)
    parents = repository.parents(commit)
    changed = set()
    for parent in parents:
        changed.update(repository.diff(parent, commit))
    areas = sorted({path.split("/")[0] for path in changed})
    message = "nothing to release"
    summary = ", ".join(areas)

    if summary:
        repository.log(summary)
        if repository.is_signed(tag):
            message = f"{tag} is ready: {summary}"
        else:
            message = f"{tag} needs a signature"

    repository.log(message)
    return message
"#,
    calls: r#"
class Repository:
    def find(self, tag):
        log("find", tag)
        return {"v1": "one", "v2": "two", "v3": "three"}[tag]

    def parents(self, commit):
        log("parents", commit)
        return {"one": [], "two": ["one"], "three": ["one", "two"]}[commit]

    def diff(self, parent, commit):
        log("diff", parent, commit)
        return [f"{parent}/file", "docs/index"]

    def is_signed(self, tag):
        log("is signed", tag)
        return tag == "v2"

    def log(self, text):
        log("log", text)

CALLS = [lambda tag=tag: check_release(tag, Repository()) for tag in ("v1", "v2", "v3", "v4")]
"#,
    left: &["message", "repository", "summary", "tag"],
    gone: &["areas"],
};

/// From httpx, `httpx/_utils.py` at e347fb5e93b91f7cf63a575f595f33db8d90fe20.
/// See LICENSES.txt.
pub const HTTPX: Scenario = Scenario {
    name: "httpx: get_environment_proxies",
    function: "get_environment_proxies",
    source: r#"
def get_environment_proxies() -> dict[str, str | None]:
    """Gets proxy information from the environment"""

    # urllib.request.getproxies() falls back on System
    # Registry and Config for proxies on Windows and macOS.
    # We don't want to propagate non-HTTP proxies into
    # our configuration such as 'TRAVIS_APT_PROXY'.
    proxy_info = getproxies()
    mounts: dict[str, str | None] = {}

    for scheme in ("http", "https", "all"):
        if proxy_info.get(scheme):
            hostname = proxy_info[scheme]
            mounts[f"{scheme}://"] = (
                hostname if "://" in hostname else f"http://{hostname}"
            )

    no_proxy_hosts = [host.strip() for host in proxy_info.get("no", "").split(",")]
    for hostname in no_proxy_hosts:
        # See https://curl.haxx.se/libcurl/c/CURLOPT_NOPROXY.html for details
        # on how names in `NO_PROXY` are handled.
        if hostname == "*":
            # If NO_PROXY=* is used or if "*" occurs as any one of the comma
            # separated hostnames, then we should just bypass any information
            # from HTTP_PROXY, HTTPS_PROXY, ALL_PROXY, and always ignore
            # proxies.
            return {}
        elif hostname:
            # NO_PROXY=.google.com is marked as "all://*.google.com,
            #   which disables "www.google.com" but not "google.com"
            # NO_PROXY=google.com is marked as "all://*google.com,
            #   which disables "www.google.com" and "google.com".
            #   (But not "wwwgoogle.com")
            # NO_PROXY can include domains, IPv6, IPv4 addresses and "localhost"
            #   NO_PROXY=example.com,::1,localhost,192.168.0.0/16
            if "://" in hostname:
                mounts[hostname] = None
            elif is_ipv4_hostname(hostname):
                mounts[f"all://{hostname}"] = None
            elif is_ipv6_hostname(hostname):
                mounts[f"all://[{hostname}]"] = None
            elif hostname.lower() == "localhost":
                mounts[f"all://{hostname}"] = None
            else:
                mounts[f"all://*{hostname}"] = None

    return mounts
"#,
    calls: r#"
PROXIES = {}

def getproxies():
    log("getproxies")
    return PROXIES

def is_ipv4_hostname(hostname):
    log("is ipv4", hostname)
    return hostname.replace(".", "").isdigit()

def is_ipv6_hostname(hostname):
    log("is ipv6", hostname)
    return hostname.startswith("::")

def call(**proxies):
    global PROXIES
    PROXIES = proxies
    return get_environment_proxies()

CALLS = [
    lambda: call(),
    lambda: call(http="a.org", all="https://b.org", no="c.org, 1.2.3.4,::1,localhost,x://y"),
    lambda: call(http="a.org", no="c.org,*"),
    lambda: call(http=7),
]
"#,
    left: &["hostname", "mounts", "no_proxy_hosts"],
    gone: &["proxy_info", "scheme"],
};

/// From fontTools, `Lib/fontTools/varLib/__init__.py` at
/// 2191a70e03309b5ff8372a30e4f842c954edb8b7. See LICENSES.txt.
pub const FONTTOOLS: Scenario = Scenario {
    name: "fontTools: _get_advance_metrics",
    function: "_get_advance_metrics",
    source: r#"
def _get_advance_metrics(font, masterModel, master_ttfs, axisTags, tableFields):
    tableTag = tableFields.tableTag
    glyphOrder = font.getGlyphOrder()

    # Build list of source font advance widths for each glyph
    metricsTag = _get_TT_tag(font, tableFields.metricsTag)
    advMetricses = [m[metricsTag].metrics for m in master_ttfs]

    # Build list of source font vertical origin coords for each glyph
    if tableTag == "VVAR" and "VORG" in master_ttfs[0]:
        vOrigMetricses = [m["VORG"].VOriginRecords for m in master_ttfs]
        defaultYOrigs = [m["VORG"].defaultVertOriginY for m in master_ttfs]
        vOrigMetricses = list(zip(vOrigMetricses, defaultYOrigs))
    else:
        vOrigMetricses = None

    vhAdvanceDeltasAndSupports = {}
    vOrigDeltasAndSupports = {}
    # HACK: we treat width 65535 as a sentinel value to signal that a glyph
    # from a non-default master should not participate in computing {H,V}VAR,
    # as if it were missing. Allows to variate other glyph-related data independently
    # from glyph metrics
    sparse_advance = 0xFFFF
    for glyph in glyphOrder:
        vhAdvances = [
            (
                metrics[glyph][0]
                if glyph in metrics and metrics[glyph][0] != sparse_advance
                else None
            )
            for metrics in advMetricses
        ]
        vhAdvanceDeltasAndSupports[glyph] = masterModel.getDeltasAndSupports(
            vhAdvances, round=round
        )

    if vOrigMetricses:
        for glyph in glyphOrder:
            # We need to supply a vOrigs tuple with non-None default values
            # for each glyph. vOrigMetricses contains values only for those
            # glyphs which have a non-default vOrig.
            vOrigs = [
                metrics[glyph] if glyph in metrics else defaultVOrig
                for metrics, defaultVOrig in vOrigMetricses
            ]
            vOrigDeltasAndSupports[glyph] = masterModel.getDeltasAndSupports(
                vOrigs, round=round
            )

    return vhAdvanceDeltasAndSupports, vOrigDeltasAndSupports
"#,
    calls: r#"
from types import SimpleNamespace as Space

def _get_TT_tag(font, tag):
    log("tag", tag)
    return tag

class Font:
    def getGlyphOrder(self):
        log("glyph order")
        return ["a", "b"]

class Model:
    def getDeltasAndSupports(self, values, round):
        log("deltas", list(values))
        if values[0] is None:
            raise ValueError("no default")
        return [round(value or 0) for value in values]

def call(tag, *widths):
    fonts = [
        {
            "hmtx": Space(metrics={"a": (width, 0), "b": (5.5, 0)}),
            "VORG": Space(VOriginRecords={"b": width}, defaultVertOriginY=880),
        }
        for width in widths
    ]
    fields = Space(tableTag=tag, metricsTag="hmtx")
    return _get_advance_metrics(Font(), Model(), fonts, ["wght"], fields)

CALLS = [
    lambda: call("HVAR", 1.2, 3),
    lambda: call("VVAR", 1.2, 0xFFFF),
    lambda: call("VVAR", 0xFFFF, 1),
]
"#,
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

/// From pytest, `src/_pytest/config/argparsing.py` at
/// eccdf3e55b5701fc05ac7b0361fb377b65b07695. See LICENSES.txt.
pub const PYTEST: Scenario = Scenario {
    name: "pytest: parse_known_and_unknown_args",
    function: "parse_known_and_unknown_args",
    source: r#"
class Parser:
    def parse_known_and_unknown_args(
        self,
        args: Sequence[str | os.PathLike[str]],
        namespace: argparse.Namespace | None = None,
    ) -> tuple[argparse.Namespace, list[str]]:
        """Parse the known arguments at this point, and also return the
        remaining unknown flag arguments.

        :returns:
            A tuple containing an argparse namespace object for the known
            arguments, and a list of unknown flag arguments.
        """
        strargs = [os.fspath(x) for x in args]
        if sys.version_info < (3, 12, 8) or (3, 13) <= sys.version_info < (3, 13, 1):
            # Older argparse have a bugged parse_known_intermixed_args.
            namespace, unknown = self.optparser.parse_known_args(strargs, namespace)
            assert namespace is not None
            file_or_dir = getattr(namespace, FILE_OR_DIR)
            unknown_flags: list[str] = []
            for arg in unknown:
                (unknown_flags if arg.startswith("-") else file_or_dir).append(arg)
            return namespace, unknown_flags
        else:
            return self.optparser.parse_known_intermixed_args(strargs, namespace)
"#,
    calls: r#"
import os
from types import SimpleNamespace as Space

FILE_OR_DIR = "file_or_dir"
sys = Space(version_info=(3, 11))

class Options:
    def parse_known_args(self, args, namespace):
        log("parse", args, namespace)
        if "--empty" in args:
            return Space(), []
        return Space(file_or_dir=args[:1]), args[1:]

def call(*args):
    parser = Parser()
    parser.optparser = Options()
    return parser.parse_known_and_unknown_args(args)

CALLS = [
    lambda: call("a", "-x", "b"),
    lambda: call("a"),
    lambda: call("--empty"),
    lambda: call(3),
]
"#,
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

/// From Poetry, `src/poetry/installation/chooser.py` at
/// 142d70d104cbec65db28619e5468496158f3584b. See LICENSES.txt.
pub const POETRY: Scenario = Scenario {
    name: "Poetry: _sort_key",
    function: "_sort_key",
    source: r#"
class Chooser:
    def _sort_key(
        self, package: Package, link: Link
    ) -> tuple[int, int, int, Version, tuple[Any, ...], int]:
        """
        Function to pass as the `key` argument to a call to sorted() to sort
        InstallationCandidates by preference.
        Returns a tuple such that tuples sorting as greater using Python's
        default comparison operator are more preferred.
        The preference is as follows:
        First and foremost, candidates with allowed (matching) hashes are
        always preferred over candidates without matching hashes. This is
        because e.g. if the only candidate with an allowed hash is yanked,
        we still want to use that candidate.
        Second, excepting hash considerations, candidates that have been
        yanked (in the sense of PEP 592) are always less preferred than
        candidates that haven't been yanked. Then:
        If not finding wheels, they are sorted by version only.
        If finding wheels, then the sort order is by version, then:
          1. existing installs
          2. wheels ordered via Wheel.support_index_min(self._supported_tags)
          3. source archives
        If prefer_binary was set, then all wheels are sorted above sources.
        Note: it was considered to embed this logic into the Link
              comparison operators, but then different sdist links
              with the same version, would have to be considered equal
        """
        build_tag: tuple[Any, ...] = ()
        binary_preference = 0
        if link.is_wheel:
            wheel = Wheel(link.filename)
            if not wheel.is_supported_by_environment(self._env):
                raise RuntimeError(
                    f"{wheel.filename} is not a supported wheel for this platform. It "
                    "can't be sorted."
                )

            # TODO: Binary preference
            pri = -(wheel.get_minimum_supported_index(self._env.supported_tags) or 0)
            if wheel.build_tag is not None:
                match = re.match(r"^(\d+)(.*)$", wheel.build_tag)
                if not match:
                    raise ValueError(f"Unable to parse build tag: {wheel.build_tag}")
                build_tag_groups = match.groups()
                build_tag = (int(build_tag_groups[0]), build_tag_groups[1])
        else:  # sdist
            support_num = len(self._env.supported_tags)
            pri = -support_num

        has_allowed_hash = int(self._is_link_hash_allowed_for_package(link, package))

        yank_value = int(not link.yanked)

        return (
            has_allowed_hash,
            yank_value,
            binary_preference,
            package.version,
            build_tag,
            pri,
        )
"#,
    calls: r#"
import re
from types import SimpleNamespace as Space

class Wheel:
    def __init__(self, filename):
        log("wheel", filename)
        self.filename = filename
        self.build_tag = None if filename == "plain" else filename

    def is_supported_by_environment(self, env):
        log("supported")
        return self.filename != "old"

    def get_minimum_supported_index(self, tags):
        log("index", tags)
        return tags.index("b")

def call(filename, is_wheel=True):
    chooser = Chooser()
    chooser._env = Space(supported_tags=["a", "b", "c"])
    chooser._is_link_hash_allowed_for_package = lambda link, package: log("hash") or True
    link = Space(is_wheel=is_wheel, filename=filename, yanked=False)
    return chooser._sort_key(Space(version=7), link)

CALLS = [
    lambda: call("plain"),
    lambda: call("12abc"),
    lambda: call("source", is_wheel=False),
    lambda: call("old"),
    lambda: call("abc"),
]
"#,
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

/// A safe line in the middle of a block, where moving it hides nothing more.
pub const NO_GAIN: &[(&str, &str)] = &[
    (
        "the caller needs every name anyway",
        r#"
def convert(path, target):
    text = read_text(path)
    rows = parse_rows(text)
    failures = []
    header = rows[0]
    columns = index_columns(header)
    width = len(columns)

    for row in rows[1:]:
        if len(row) != width:
            failures.append(row)
            continue
        target.write(row, columns)

    if failures:
        target.write_failures(header, failures)
        target.attach(path, text)

    target.close()
    return width - len(failures)
"#,
    ),
    (
        "the helper can keep the line",
        r#"
def summarize(path, target):
    text = read_text(path)
    rows = parse_rows(text)
    total = 0
    header = rows[0]
    column = header.index("amount")
    for row in rows[1:]:
        total += int(row[column])

    if total > 1000:
        target.warn(path)
        target.write("too much", total)
    elif total < 0:
        target.warn(path)
        target.write("too little", total)
    else:
        target.write("total", total)

    target.close()
    return total
"#,
    ),
    (
        "the line is already at the edge",
        r#"
def collect(path, store):
    failures = []
    text = read_text(path)
    rows = parse_rows(text)
    header = rows[0]
    columns = index_columns(header)
    orders = []
    for row in rows[1:]:
        orders.append(make_order(row, columns))

    for order in orders:
        try:
            store.save(order)
        except ValueError as error:
            failures.append((order, str(error)))

    if failures:
        notify(path, failures)

    return len(orders) - len(failures)
"#,
    ),
    (
        "the function is short",
        r#"
def load(path, store):
    text = read_text(path)
    failures = []
    rows = parse_rows(text)
    for row in rows:
        store.save(row, failures)
    return failures
"#,
    ),
];
