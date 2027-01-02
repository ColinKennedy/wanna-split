"""Run the example. The Rust tests compare what each version logs."""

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
