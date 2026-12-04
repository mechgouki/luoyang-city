"""URLs of the functional R27 entries for browser checks of retired homepage layouts."""

def r27_url(base, page='index.html'):
    entry, separator, fragment = page.partition('#')
    archived = {'index.html': 'homepage-r27-index.html', 'v3.0-dual.html': 'homepage-r27-dual.html'}
    return base + archived[entry or 'index.html'] + separator + fragment
