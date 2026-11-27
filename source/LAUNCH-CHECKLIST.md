# Prestige Plumbing Werks: launch checklist (108 pages)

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

## Migrated from the live site (done)
- 25 blog posts at their original URLs, with their photos. Phone numbers in the posts were updated to 959-590-8065.
- Blog index, plus the year and month archives and the category pages at their original URLs. The archives are noindex so they don't compete with the posts.
- Team page and 9 profiles with photos and bios, the careers page, Privacy, Terms and SMS Terms.
- New: site search (/site-search/, noindex).

## Legal text needs approval
The live Terms and SMS Terms pages contain Scorpion's placeholder "Client-approved legal text goes here."
The placeholder line was removed in migration, but the remaining text was never marked as approved.
Have Prestige (or their attorney) approve Privacy, Terms and SMS Terms before launch.

## Need from Prestige
1. Logo: the dark and light logos are migrated now. The Illustrator file is still wanted for a crisp SVG version.
2. Photos: all copied into assets/img by the repo workflow. Send any newer photos, like finished jobs.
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
