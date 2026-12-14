# mazucta portfolio

Static site, three languages: `/` (RU), `/en/`, `/et/`.

    python3 build.py                     # template.html + strings.py -> site/
    cd site && python3 -m http.server    # preview

Texts live in `strings.py`; the build fails if a language misses a key. Render (Static Site) runs `python3 build.py` and publishes `site/`. Set `BASE_URL` in Render env to the real address (canonical, hreflang, sitemap).
