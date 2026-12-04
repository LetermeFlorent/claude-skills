import re

from net import audited, finding

COMPRESS_RULE, CACHE_RULE, TRANSPORT_RULE = 5, 6, 9
NGINX = re.compile(r"^\s*(server|http|location)\b[^{]*\{")
APACHE = re.compile(r"<VirtualHost|^\s*RewriteEngine\b", re.IGNORECASE)
CADDY = "Caddyfile"
HTACCESS = ".htaccess"
CONF = ".conf"
NGINX_KIND, CADDY_KIND, APACHE_KIND = "nginx", "caddy", "apache"
NGINX_ON = re.compile(r"^\s*(gzip|brotli|gzip_static|brotli_static)\s+on\s*;")
SERVER_BLOCK = re.compile(r"^\s*server\s*\{")
TLS_LISTEN = re.compile(r"^\s*listen\s+[^;]*\bssl\b")
HTTP2 = re.compile(r"\bhttp2\b")
STATIC_LOCATION = re.compile(r"^\s*location\s+[^{]*(assets|static|\\\.\(|\.(js|css|woff2?|png|webp|svg))[^{]*\{")
CACHED = re.compile(r"^\s*expires\s|Cache-Control", re.IGNORECASE)
CADDY_ENCODE = re.compile(r"^\s*encode\b")
APACHE_COMPRESS = re.compile(r"DEFLATE|BROTLI|mod_deflate|mod_brotli", re.IGNORECASE)
NO_STORE = re.compile(r"no-store")
APP_SERVER = re.compile(r"\bcreateServer\s*\(|\bexpress\s*\(\s*\)|\bnew\s+Hono\s*\(|\bFastify\s*\(|\bfastify\s*\(|"
                        r"\bFastAPI\s*\(|\bFlask\s*\(|\bhttp\.ListenAndServe\w*\s*\(|\baxum::serve\s*\(|"
                        r"\bHttpServer::new\s*\(|\bBun\.serve\s*\(|\bDeno\.serve\s*\(")
APP_COMPRESS = re.compile(r"content-encoding|\bcompression\s*\(|GZipMiddleware|CompressionLayer|flask_compress|"
                          r"@fastify/compress|hono/compress|\bCompress\s*\(", re.IGNORECASE)


def kind(item):
    name = item["path"].name
    if name == CADDY:
        return CADDY_KIND
    if name == HTACCESS or any(APACHE.search(line) for line in item["lines"]):
        return APACHE_KIND
    if item["path"].suffix == CONF and any(NGINX.match(line) for line in item["lines"]):
        return NGINX_KIND
    return None


def _first(lines, pattern):
    return next((index for index, line in enumerate(lines) if pattern.search(line)), 0)


def _block_end(lines, start):
    depth = 0
    for row in range(start, len(lines)):
        depth += lines[row].count("{") - lines[row].count("}")
        if depth <= 0:
            return row + 1
    return len(lines)


def nginx(item, compressed):
    lines, found = item["lines"], []
    if not compressed:
        found.append(finding(COMPRESS_RULE, item, _first(lines, SERVER_BLOCK),
                             "gzip and brotli never turned on in the project's nginx files"))
    file_http2 = any(re.match(r"^\s*http2\s+on\s*;", line) for line in lines)
    for index, line in enumerate(lines):
        if TLS_LISTEN.match(line) and not HTTP2.search(line) and not file_http2:
            found.append(finding(TRANSPORT_RULE, item, index, "TLS listener without HTTP/2"))
        body = lines[index:_block_end(lines, index)]
        if STATIC_LOCATION.match(line) and not any(CACHED.search(text) for text in body):
            found.append(finding(CACHE_RULE, item, index, "static files served with no cache lifetime"))
    return found


def configs(files, project):
    found, kinds = [], {id(item): kind(item) for item in project}
    compressed = any(kinds[id(item)] == NGINX_KIND and any(NGINX_ON.match(line) for line in item["lines"])
                     for item in project)
    for item in files:
        server = kind(item)
        if server == NGINX_KIND:
            found += nginx(item, compressed)
        elif server == CADDY_KIND and not any(CADDY_ENCODE.match(line) for line in item["lines"]):
            found.append(finding(COMPRESS_RULE, item, 0, "Caddy site with no encode directive"))
        elif server == APACHE_KIND and not any(APACHE_COMPRESS.search(line) for line in item["lines"]):
            found.append(finding(COMPRESS_RULE, item, 0, "Apache config with no compression"))
    return found, any(kinds.values())


def app_server(files, project):
    if any(APP_COMPRESS.search(line) for item in audited(project) for line in item["lines"]):
        return []
    return [finding(COMPRESS_RULE, item, index, "server answers uncompressed: no compression in code, no proxy config")
            for item in audited(files) for index, line in enumerate(item["lines"]) if APP_SERVER.search(line)]


def no_store(files):
    return [finding(CACHE_RULE, item, index, "no-store forbids every reuse of the response")
            for item in audited(files) for index, line in enumerate(item["lines"]) if NO_STORE.search(line)]


def check(files, root, config):
    project = config.get("project_files") or files
    found, proxied = configs(files, project)
    if not proxied:
        found += app_server(files, project)
    return found + no_store(files), {}
