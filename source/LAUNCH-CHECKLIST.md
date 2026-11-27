# Prestige Plumbing Werks: multi-page site launch checklist

## What's built (46 pages)
- Homepage with four-tap booking. Inner pages link to it with the room already picked, e.g. /?area=heater#book.
- 19 service pages at the same URLs as the live site, including both water heater subpages.
- Services hub (/plumbing-services/) and areas hub (/areas-we-serve/).
- 7 town pages, including a new /burlington-plumbing-services/.
- 10 town + service pages at the same URLs as the live site (Avon, Bristol, Farmington).
- About, FAQ, Offers, Reviews, Contact, Golden Throne Club (new), HTML site map and a 404 page.

## Built into every page
- Unique title (60 characters or fewer) and meta description (160 or fewer), checked automatically at build.
- Canonical URL, Open Graph and Twitter tags.
- One H1, ordered headings and visible breadcrumbs.
- Schema graph: Plumber business, WebSite, WebPage and BreadcrumbList, plus Service and FAQPage on service, town and club pages, and Offer on offers and club.
- Internal links: related services, service ↔ town links, nearby towns, footer services and towns.
- sitemap.xml with lastmod for every built page, and robots.txt.
- Same design, smooth scroll, reveals and sticky booking bar on every page, and a mobile menu.
- Lighthouse, mobile and desktop, on the home, service, town, town + service, FAQ, contact, club and hub pages:
  SEO 100, Accessibility 100, Performance 98–100, Best Practices 96 (the 4 points are sandbox-only network errors). Layout shift 0 everywhere.

## Migrate before launch (these URLs exist on the live site and are linked here)
- /about/careers/
- /staff-profiles/ and the 9 profile pages
- /blog/: about 30 posts plus the monthly archives. Keep the same URLs, or 301 each one.
- /privacy-policy/ and /terms-conditions/: copy the current legal text over.
Until they're migrated, these links will 404 on the new host.

## Need from Prestige
1. Logo files (the Illustrator file), plus a favicon.
2. The photo files. They currently load from Scorpion's WordPress.
3. CT plumbing license number.
4. Business hours, to add to the schema and footer.
5. Confirm 959-590-8065 can receive texts.
6. Google review link from their Business Profile.
7. Google Tag Manager ID. Events already fire: booking_step, booking_submit, phone_click, book_click.

## At launch
- Confirm Prestige owns the domain, Google Business Profile, Search Console and Analytics.
- Submit sitemap.xml in Search Console, and run Google's Rich Results Test on a service page.
- Update every directory listing to 959-590-8065 and 256 Spielman Hwy.
- Set the host to serve 404.html for missing pages, with gzip or brotli compression and HTTPS.

## Editing
Content lives in gen/content.py. Run `python3 gen/build.py` to regenerate, then minify (see README).
