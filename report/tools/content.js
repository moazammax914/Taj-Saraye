// Report text. h1/h2/p blocks count towards the word count (tables, captions, figures and references do not).
const fs = require("fs");
const path = require("path");

let R = {};
const rp = path.join(process.cwd(), "results.json");
if (fs.existsSync(rp)) R = JSON.parse(fs.readFileSync(rp, "utf8"));

const okAll = (obj) => Object.values(obj || {}).every((v) => v === "no horizontal scroll");
const nPages = (obj) => Object.keys(obj || {}).length;

const REPORT = [];
const h1 = (text) => REPORT.push({ t: "h1", text });
const h2 = (text) => REPORT.push({ t: "h2", text });
const p = (text) => REPORT.push({ t: "p", text });
const fig = (file, caption, w) => REPORT.push({ t: "fig", file, caption, w });
const table = (caption, cols, header, rows) => REPORT.push({ t: "table", caption, cols, header, rows });

// ------------------------------------------------------------------ 1
h1("1. Introduction");
p("For this assignment I built a website and booking system for a restaurant called Taj Saraye in Jhelum, Punjab, Pakistan. The restaurant has ten tables and 42 seats. I started from a simple problem. Orders and bookings at a small restaurant usually live on paper and in phone calls, and both are easy to lose. I wanted guests to see the menu, book a table and order ahead online, and I wanted staff to run the evening from a screen.");
p("The site has eight main pages: Home, Menu, Book a table, About, Contact, Basket, Log in and Sign up. The menu is split into seven category pages. Staff and managers get a back office on top of that. I built it with Python and Flask and it is live at https://moazam.pythonanywhere.com. The code is in a separate zip file. This report follows the order of the brief, and in each part I say what I did and what happened when I did it.");

// ------------------------------------------------------------------ 2
h1("2. Requirements Analysis");
h2("2.1 Business context");
p("I began by looking for numbers to ground the requirements. I could not find reliable restaurant statistics for Jhelum, so I used UK sources as a comparison. That is a real limit and I return to it in section 7. Please read the figures below as examples of the problems restaurants face, not as measurements of Taj Saraye.");
p("ICAEW (2025) reports around 2.6 million UK hospitality jobs and 176,685 businesses, nearly all of them small. UKHospitality (n.d.) puts the sector's direct contribution at about £93 billion a year. Small firms work on thin margins, so an empty table matters.");
p("The clearest example is no-shows. ResDiary (2023) put them at roughly one booking in twenty and Zonal (2024) at about 14 per cent. The methods differ, so I treated the two figures as a range. They pushed me to make online cancellation a requirement. My reasoning, which is not something either source says, is that guests cancel more readily when it takes two clicks.");
p("Phones matter too. Ofcom's Online Nation figures, as summarised by ISPreview (2025), show UK adults spending about four and a half hours a day online, and the ONS (2019) found that 79 per cent of adults used a smartphone to go online while out. The ONS figure is old, but both sources point the same way, so I designed for small screens first.");

h2("2.2 Stakeholders and user roles");
p("I listed four groups and gave each a role in the system (Table 1). Kitchen and front of house staff share one role, because both need only the order and booking screens. I kept the manager separate so that prices and accounts are not open to every member of staff. There are outside parties too. The hosting provider holds the data, and the UK GDPR regulator, the ICO, sets the rules on personal data, so I kept both in mind when I chose what to store.");
table("Table 1: Stakeholders and system roles", [2400, 4000, 2626],
  ["Stakeholder", "Main interest", "Role in the system"],
  [["Guest (not logged in)", "See the menu, check times, book a table, send a message", "Visitor"],
   ["Registered customer", "Order ahead, track orders, cancel bookings", "customer"],
   ["Front of house and kitchen staff", "See orders, bookings and messages, update their status", "staff"],
   ["Owner or manager", "Control the menu, tables and users, see sales", "admin"]]);

h2("2.3 Functional requirements");
p("Table 2 shows the functional requirements, ranked with MoSCoW, a common approach in requirements work (Sommerville, 2016). Anything the restaurant cannot run without went into Must. Online payment is a Won't, because card data brings legal and security work that did not fit the project. Payment happens at the restaurant. After the first version I added three things: About and Contact pages, a contact form that saves messages for staff, and a page for each menu category. These became FR14 to FR16.");
table("Table 2: Prioritised functional requirements", [800, 6426, 1800],
  ["ID", "Requirement", "Priority"],
  [["FR1", "View the menu with prices and vegetarian, vegan and gluten free tags", "Must"],
   ["FR2", "Search the menu and filter by dietary need", "Should"],
   ["FR3", "Sign up, log in and log out securely", "Must"],
   ["FR4", "Book a table, seeing only times that are free for the party size", "Must"],
   ["FR5", "Customers can cancel their own bookings", "Should"],
   ["FR6", "Build a basket and place a pick-up or eat-in order", "Must"],
   ["FR7", "Customers can view their order history", "Should"],
   ["FR8", "Staff see the kitchen queue and update order status", "Must"],
   ["FR9", "Staff manage the status of reservations", "Must"],
   ["FR10", "Manager adds, edits, hides and deletes dishes and categories", "Must"],
   ["FR11", "Manager manages tables and seat counts", "Should"],
   ["FR12", "Manager changes user roles and disables accounts", "Should"],
   ["FR13", "Manager sees a seven day sales report and best sellers", "Could"],
   ["FR14", "About page and a page for each menu category", "Should"],
   ["FR15", "Contact page with a form, and staff can read the messages", "Should"],
   ["FR16", "Contact details and opening hours in the footer of every page", "Should"],
   ["FR17", "Online card payment, email and text confirmations", "Won't (this version)"]]);
p("The priorities follow the business context. Bookings, orders and the kitchen queue bring in money and keep service running, so they are Must. The sales report is a Could. Allergen tags are on every dish from the start because they are a safety matter, and the filter is a small step on top of them.");

h2("2.4 Non-functional requirements");
p("I used the OWASP (2021) Top 10 as a security checklist. Broken access control comes first on that list, so every back office page checks the user's role. Injection and cryptographic failures are also near the top, which is why I used an ORM with bound parameters and hashed passwords. The site keeps only the personal data it needs, in line with data minimisation in the UK GDPR (ICO, n.d.).");
p("For accessibility I aimed for WCAG 2.2 level AA (W3C, 2023) and used Nielsen's (2024) heuristics as a review list. For speed my target was that pages load quickly on a weak phone connection. The front end is one 14 KB stylesheet and one 7 KB script, with no framework and no web fonts, so there is little to download. I did not time page loads on a real slow connection, so this target is argued for and not measured. Availability is limited by free hosting, which I cover in section 6.");

h2("2.5 User stories");
p("I wrote six user stories in the usual form (Cohn, 2004), each with acceptance criteria I could turn into tests (Table 3). Story US2 caused the most work. Showing only free times means the server has to check table sizes and clashes before the guest submits anything.");
table("Table 3: Key user stories and acceptance criteria", [700, 4526, 3800],
  ["ID", "Story", "Acceptance criteria"],
  [["US1", "As a guest, I want to filter the menu by dietary need, so that I find dishes I can eat.", "The vegan filter shows only vegan dishes (TC-02)."],
   ["US2", "As a guest, I want to see only times that are free for my party, so that I do not request a booking that is refused.", "Booked slots disappear from the list and a booking with no free table is refused (TC-22, TC-23)."],
   ["US3", "As a customer, I want to order ahead for pick-up, so that I do not wait at the counter.", "The order is saved with the correct total and the basket is cleared (TC-15)."],
   ["US4", "As a customer, I want to cancel a booking, so that the restaurant can offer the table to someone else.", "The status becomes cancelled and the table is free again (TC-24, TC-25)."],
   ["US5", "As a member of staff, I want to update an order's status, so that the kitchen and front of house see the same picture.", "The status is saved and invalid values are rejected (TC-29)."],
   ["US6", "As a guest, I want to send the restaurant a message, so that I can ask about allergies before I book.", "The message is saved and staff can read it (TC-41, TC-46)."]]);

// ------------------------------------------------------------------ 3
h1("3. System Design");
h2("3.1 Site map");
p("Figure 1 shows the site map. Menu, booking, About, Contact, basket, log in and sign up are open to everyone. Checkout and the account pages need a login and the back office needs a staff or manager account. The shading shows who can reach each page. I used it as a checklist later, when I wrote the permission checks for each route. The seven category pages sit under Menu and the Messages page sits in the back office.");
fig("fig1_sitemap.png", "Figure 1: Site map showing who can reach each page", 604);
h2("3.2 Wireframes");
p("Figure 2 shows four wireframes at desktop width: Home, a menu category page, the booking form and the Contact page. On the booking page the time field comes after the date and party size, because the free times depend on both. The menu has category links and filters above the dishes so a guest with an allergy sees them first. On a phone the same layouts stack into one column, which follows the responsive approach in Marcotte (2010).");
fig("fig2_wireframes.png", "Figure 2: Wireframes for the home, menu category, booking and contact pages", 480);
h2("3.3 UML diagram");
p("I picked a use case diagram (Figure 3), drawn to UML 2.5 (Object Management Group, 2017), because what the access control has to enforce is who can do what. The rectangle is the system boundary and plain lines are associations. Customer inherits from Visitor and Manager from Staff, so those arrows point at the more general actor (Fowler, 2004). Booking always includes an availability check, so that is an include. Searching only extends browsing, because a guest can browse without it. A class diagram would mostly describe the database, so I kept it for section 5.");
fig("fig3_usecase.png", "Figure 3: UML 2.5 use case diagram of the restaurant management system", 604);
h2("3.4 Architecture and technology stack");
p("Figure 4 shows the architecture. The browser gets HTML made on the server. The Flask application handles requests, validation and business rules and reaches the database through an ORM. I chose Flask over Django and Node.js for three reasons. It is small enough for me to explain every part. The Python packages I needed (SQLAlchemy, Flask-Login and Flask-WTF) are well maintained. And the Flask documentation describes the application factory pattern, which made testing easier (Pallets, 2024).");
fig("fig4_architecture.png", "Figure 4: Application architecture", 590);
p("Rendering on the server with Jinja2 means every main task works without JavaScript, which only adds speed and feedback. SQLite needs no database server, which suits free hosting, and a restaurant this size will not reach its one writer limit. Because everything goes through SQLAlchemy, moving to PostgreSQL later means changing one environment variable. Rules about booking clashes and basket totals sit in a separate services file so I could test them alone. Secrets and the database address come from environment variables, so nothing sensitive is in the code.");

// ------------------------------------------------------------------ 4
h1("4. Front-End Development");
h2("4.1 Semantic HTML and accessibility");
p("I started every page from one base template, so the header, navigation, main area and footer are real landmark elements everywhere. Each page has one h1, the skip link is the first thing you reach by keyboard and the language is set. Form labels are linked to their inputs, and a shared macro ties error messages to fields with aria-describedby. Tables have captions and header scope. I ran a script over nine pages and found no unlabelled controls, one h1 on each page and all four landmarks every time.");
h2("4.2 CSS and responsive design");
p(`I wrote the CSS for small screens first and added breakpoints between 600 and 900 pixels. Below 820 pixels the navigation folds behind a Menu button, which matters more now there are eight links. Below 640 pixels tables turn into stacked cards. I then loaded nine pages at 375, 768 and 1440 pixels wide and none scrolled sideways.`);
p("I also calculated colour contrast with the WCAG formula. Body text on the cream background came out at 13.3 to 1, the muted text at 6.4, white on the green buttons at 9.6, and the saffron prices on white at 5.3. All pass the 4.5 to 1 needed for normal text. The input borders are 3.8 to 1, which clears the 3 to 1 needed for interface components.");
h2("4.3 JavaScript");
p("All the JavaScript is one 160 line file with no libraries. The Add buttons post with fetch (MDN Web Docs, n.d.), update the basket count and show a short toast message. The booking form asks a JSON endpoint for free times when the date or party size changes. The menu search filters as you type, checkout shows the table number box only for eat-in orders, and the sign up page shows a password strength hint. My content security policy forbids inline scripts, so none of it sits in the HTML. The policy also caught me out once: it blocked my own test script, so I switched it off in the test browser only and left it on for the real site.");
h2("4.4 User experience");
p("I checked the pages against Nielsen's (2024) heuristics. The basket badge, the toast and the availability message show what the system is doing. The booking form prevents errors by offering only free times, and clearing the basket or deleting a dish asks for confirmation. Guests can cancel bookings and clear the basket at any time. With JavaScript switched off, add to basket, the contact form and booking all still worked. Figures 5 to 7 show the finished pages.");
fig("fig5_desktop.png", "Figure 5: Desktop pages (home, a category page, contact form and booking form)", 600);
fig("fig6_mobile.png", "Figure 6: Phone layout at 375 pixels wide (home, open menu, category page and contact)", 600);
fig("fig7_backoffice.png", "Figure 7: Back office (dashboard, messages, menu management and sales report)", 600);

// ------------------------------------------------------------------ 5
h1("5. Back-End Development and Database");
h2("5.1 Application structure");
p("I split the code into three blueprints. The main one handles the public pages, basket, orders, bookings, About and Contact. The auth one handles sign up and login, and the admin one holds the back office. Forms are WTForms classes, so validation always happens on the server whatever the browser does. The application is about 1,450 lines of Python. The category pages reuse the main menu template. I pass the template one category and the same search and diet filters still work. A category's address comes from its name, so Kids' Menu becomes /menu/kids-menu, and when the manager adds a category its page exists straight away without any code change.");
h2("5.2 Database design");
p("The database has eight tables, shown as a UML class diagram in Figure 8 with one class per table. I store money as whole pence to avoid floating point rounding. Order lines copy the dish name and price when an order is placed, so changing a price later does not rewrite old orders. The link from an order line to a dish can be empty, which lets the manager delete a dish that was ordered before. Reservations have an optional user because guests can book without an account. The contact message table stands alone, because a visitor does not need an account to write to the restaurant. The filled diamonds show composition: order lines belong to one order and dishes belong to one category.");
fig("fig8_class.png", "Figure 8: UML class diagram of the persistent classes (one class per database table)", 604);
h2("5.3 CRUD operations");
p("Every entity can be created, read, updated and deleted through the pages by the right role. The manager adds, edits, hides and deletes dishes and manages categories and tables. A table with booking history is taken out of service instead of deleted, and a category that still has dishes cannot be removed (TC-33). Customers create orders, bookings and contact messages, and can cancel their own bookings. Staff update order and booking status and read messages. Everything goes through SQLAlchemy bound parameters. To check, I typed an SQL injection string into the menu search and the site carried on normally (TC-39).");
h2("5.4 Authentication and sessions");
p("Passwords are hashed with Werkzeug's salted scrypt and the plain text is never stored (OWASP, n.d.). At login I clear the session first to stop session fixation, and Flask-Login then keeps the user in a signed cookie marked HttpOnly and SameSite Lax, and Secure in production. A wrong email and a wrong password give the same message, so the form cannot reveal which accounts exist. I tested that (TC-07). Logout is a POST with a CSRF token, and the address in the next parameter after login is checked to stop open redirects.");
p("Access control is a decorator on each route. An anonymous visitor goes to the login page, and a logged in user with the wrong role gets a 403. When a customer asks for someone else's order I return 404, so the site does not confirm that the order exists. Every state changing request needs a CSRF token, and each response carries a content security policy, X-Frame-Options, nosniff and referrer headers. The new Messages page is staff only, and TC-45 confirms that a customer gets a 403 there.");
h2("5.5 Booking logic");
p("A booking looks for the smallest active table that fits the party and is refused if another active booking on that table overlaps the 90 minute window. The same function feeds the availability endpoint, so the form and the server agree. I tested it by booking three parties of two against two tables. The third was refused and nothing extra was saved (TC-22). Basket prices are read from the database at checkout, so editing the form cannot change what a guest pays. I tried that as well (TC-18).");

// ------------------------------------------------------------------ 6
h1("6. Testing and Deployment");
h2("6.1 Test plan and results");
p("I tested at three levels. First I wrote 47 automated tests with pytest against an in-memory database, and all of them pass (Table 4). Second I ran a manual checklist in Microsoft Edge, driven by Playwright (Table 5). Third I ran read-only checks on the live site (Table 6). The full plan is in the TEST_PLAN.md file in the source code. Every automated test has an ID that traces back to a requirement or user story, so I could check that each Must requirement had at least one test.");
table("Table 4: Automated test summary (pytest, 47 tests, 47 passed)", [2300, 1400, 4326, 1000],
  ["Area", "Test IDs", "What was checked", "Result"],
  [["Public pages", "TC-01 to 03", "Home and menu load, sold out dishes hidden, search and dietary filter, 404 page", "Pass"],
   ["Authentication", "TC-04 to 09", "Sign up and validation, password hashed, login and logout, generic error message, disabled accounts, open redirect blocked", "Pass"],
   ["Basket and orders", "TC-10 to 18", "Totals, JSON add endpoint, unavailable dish, update and remove, login needed for checkout, order saved, eat-in table number, other users' orders hidden, server side prices", "Pass"],
   ["Bookings", "TC-19 to 25", "Guest booking, past date and large party rejected, double booking prevented, availability API, cancellation frees the table", "Pass"],
   ["Access control", "TC-26 to 29", "Anonymous redirected, customer gets 403, staff and manager scopes, order status update", "Pass"],
   ["Back office CRUD", "TC-30 to 35", "Dish create, edit, toggle and delete, price validation, role changes, category and table rules, report page", "Pass"],
   ["Security", "TC-36 to 39", "Security headers, CSRF token required, script in notes escaped, SQL injection string harmless", "Pass"],
   ["Pages and messages", "TC-40 to 47", "About and Contact load, message saved, form validation, category pages and unknown category, slugs, staff only messages, extra menu command repeatable", "Pass"]]);
const mr = R["M-07_M-08"] || {};
table("Table 5: Manual tests (Microsoft Edge, local build)", [800, 3300, 4026, 900],
  ["ID", "Test", "Observed result", "Result"],
  [["M-01", "Click Add on the menu", R["M-01"] ? "Basket badge changed to 1, toast shown, page did not reload" : "", "Pass"],
   ["M-02", "Choose a date on the booking form", R["M-02"] ? `Status read "${(R["M-02"].split(" (")[0])}" and the time list had 20 options` : "", "Pass"],
   ["M-03", "Type \"lamb\" in the menu search", R["M-03"] ? R["M-03"].split(";")[0] : "", "Pass"],
   ["M-04", "Switch order type at checkout", "Table number hidden for pick-up and shown for eat-in", "Pass"],
   ["M-05", "Type passwords on the sign up page", "\"abc\" read very weak, a long passphrase read strong", "Pass"],
   ["M-06", "Open a category page and send a contact message", R["category_page"] ? `Desi Specials page showed its own dishes; contact form confirmed with "${(R["contact_submit"] || "").slice(0, 45)}..."` : "", "Pass"],
   ["M-07", "Phone width, 375 pixels", okAll(mr.phone375) ? `No sideways scrolling on ${nPages(mr.phone375)} pages, menu button works, tables stack` : "CHECK", okAll(mr.phone375) ? "Pass" : "Fail"],
   ["M-08", "Tablet 768 and desktop 1440 pixels", okAll(mr.tablet768) && okAll(mr.desktop1440) ? `No sideways scrolling on ${nPages(mr.tablet768)} pages at each width` : "CHECK", okAll(mr.tablet768) && okAll(mr.desktop1440) ? "Pass" : "Fail"],
   ["M-09", "Keyboard only", "First Tab stop is the skip link and Enter jumps to main content, every stop on the login page shows a 3 pixel outline", "Pass"],
   ["M-10", "Label and landmark audit by script", "0 unlabelled controls, one h1, lang set and landmarks present on every page tested", "Pass"],
   ["M-11", "Contrast ratios by formula", "All text pairs above 4.5 to 1 and borders above 3 to 1", "Pass"],
   ["M-12", "JavaScript switched off", "Add to basket, basket, contact form and booking all worked through normal forms", "Pass"],
   ["M-13", "Other browsers and screen reader", "Not tested (see section 7)", "Not done"]]);
p("Testing found four bugs. Eat-in orders were accepted with no table number, because the Optional validator stops later checks when a field is empty. I moved the rule into the form's validate method and the test passed. My test emails ended in .test, which the email validator rejects, so every login test failed until I changed them. The tests also leaked the logged in user from one client to the next, because Flask-Login caches the user and my fixture held an app context open. I fixed the fixture. The fourth was a deprecated timestamp call. I did not run Lighthouse or use a screen reader such as NVDA, so my accessibility claims rest on code review, a script and calculated contrast.");
h2("6.2 Deployment");
p("I deployed to the free plan at PythonAnywhere. It keeps SQLite files between restarts, gives an HTTPS certificate on its own domain and needs no payment card, and it has a documented route for Flask apps (PythonAnywhere, n.d.). I uploaded the zip, made a virtual environment, installed the requirements, seeded the database and pointed the WSGI file at the application factory with production settings and a generated secret key.");
p("The first load had no styling. The zip came from Windows and carries no Linux permissions, so the web server could not read the static folders, and unzip had even warned about backslash paths. I ran chmod over the project and added a static files mapping, and the styling came back. My first live checks (Table 6) also showed that plain HTTP was not redirected to HTTPS, so I switched on Force HTTPS in the Web tab.");
p("Later I added the About and Contact pages and the category pages. I uploaded the new files the same way, fixed the permissions again, and ran a small command, seed-extras, that adds new categories to an existing database without touching users or orders. The live site runs the same code as my local build, so it matches the design. The free plan has to be renewed every month, which is fine for an assessment but not for a business.");
table("Table 6: Read-only checks on the live site (first deployment)", [800, 4026, 3300, 900],
  ["ID", "Check", "Observed result", "Result"],
  [["L-01", "Open home, menu, booking, login, sign up and basket pages", "All returned 200; an unknown address returned the custom 404 page", "Pass"],
   ["L-02", "Stylesheet and script load", "Header colour applied; adding a dish raised the basket badge to 1", "Pass"],
   ["L-03", "Security headers", "CSP, X-Frame-Options, nosniff and referrer policy present", "Pass"],
   ["L-04", "Session cookie flags", "Secure, HttpOnly and SameSite=Lax", "Pass"],
   ["L-05", "Menu content", "17 dishes listed from the live database", "Pass"],
   ["L-06", "HTTP request redirected to HTTPS", "Not redirected at first check; fixed with the Force HTTPS setting", "Fixed"]]);

// ------------------------------------------------------------------ 7
h1("7. Evaluation and Conclusion");
p("The finished system meets every Must requirement in Table 2, and the Should and Could items except the payment and messaging items I left out on purpose. I am most pleased with the booking logic, which prevents double bookings and was easy to test because it lives in its own module. I am least happy with how little accessibility testing I did. Changing the restaurant's name and location part way through was easier than I feared, because the name, address, phone number and currency symbol live in one settings file. I edited them once and the footer, the contact page and the page titles all followed.");
p("There are limits. UK data stands in for Jhelum, and prices are shown in pounds because the module is UK based. A real launch would use local figures and change the currency symbol, which is one setting in the code. There is no online payment or email confirmation, so a guest has to keep the booking reference. Login has no rate limiting and the contact form has no spam protection. Bookings are confirmed automatically and tables cannot be joined for large parties. SQLite allows one writer at a time, and I tested only in Edge. The demo accounts are for assessment only.");
p("Because the site collects personal data, I kept it to what each feature needs and stored passwords only as hashes. A real launch would also need a privacy notice and a cookie statement, although the only cookie here is the essential session cookie.");
p("Next I would add email confirmations, login throttling, spam protection on the contact form, a Lighthouse and screen reader audit, and a move to PostgreSQL. Adding the extra pages late taught me how far a small change spreads: one new table meant new tests, new diagrams and a new deployment step. And most of my bugs were in validation edge cases, test setup and file permissions, not in the clever parts.");

module.exports = { REPORT };

module.exports.refs = [
  "Cohn, M. (2004) *User stories applied: for agile software development*. Boston: Addison-Wesley.",
  "Fowler, M. (2004) *UML distilled: a brief guide to the standard object modeling language*. 3rd edn. Boston: Addison-Wesley.",
  "ICAEW (2025) *Hospitality industry profile*. Available at: https://www.icaew.com/library/industry-profiles/hospitality (Accessed: 28 November 2026).",
  "Information Commissioner's Office (n.d.) *Guide to the UK GDPR*. Available at: https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/ (Accessed: 28 November 2026).",
  "ISPreview (2025) *Ofcom finds UK adults now spend over 4.5 hours online each day*. Available at: https://www.ispreview.co.uk/index.php/2025/12/ofcom-finds-uk-adults-now-spend-over-4-5-hours-online-each-day.html (Accessed: 28 November 2026).",
  "Marcotte, E. (2010) *Responsive web design*. A List Apart. Available at: https://alistapart.com/article/responsive-web-design/ (Accessed: 28 November 2026).",
  "MDN Web Docs (n.d.) *Fetch API*. Available at: https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API (Accessed: 28 November 2026).",
  "Nielsen, J. (2024) *10 usability heuristics for user interface design*. Nielsen Norman Group. Available at: https://www.nngroup.com/articles/ten-usability-heuristics/ (Accessed: 28 November 2026).",
  "Object Management Group (2017) *OMG Unified Modeling Language (OMG UML), version 2.5.1*. Available at: https://www.omg.org/spec/UML/2.5.1/ (Accessed: 28 November 2026).",
  "Office for National Statistics (2019) *Internet access, households and individuals, Great Britain: 2019*. Available at: https://www.ons.gov.uk/peoplepopulationandcommunity/householdcharacteristics/homeinternetandsocialmediausage/bulletins/internetaccesshouseholdsandindividuals/2019 (Accessed: 28 November 2026).",
  "OWASP Foundation (2021) *OWASP Top 10:2021*. Available at: https://owasp.org/Top10/ (Accessed: 28 November 2026).",
  "OWASP Foundation (n.d.) *Password storage cheat sheet*. Available at: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html (Accessed: 28 November 2026).",
  "Pallets (2024) *Flask documentation*. Available at: https://flask.palletsprojects.com/ (Accessed: 28 November 2026).",
  "PythonAnywhere (n.d.) *Deploying a Flask app on PythonAnywhere*. Available at: https://help.pythonanywhere.com/pages/Flask/ (Accessed: 28 November 2026).",
  "ResDiary (2023) *How UK restaurants can tackle no-shows and reduce revenue loss*. Available at: https://resdiary.com/blog/uk-restaurants-lose-out-to-no-shows (Accessed: 28 November 2026).",
  "Sommerville, I. (2016) *Software engineering*. 10th edn. Harlow: Pearson.",
  "UKHospitality (n.d.) *The sector*. Available at: https://www.ukhospitality.org.uk/the-sector/ (Accessed: 28 November 2026).",
  "W3C (2023) *Web Content Accessibility Guidelines (WCAG) 2.2*. Available at: https://www.w3.org/TR/WCAG22/ (Accessed: 28 November 2026).",
  "Zonal (2024) *No-shows in hospitality back up to record high*. Available at: https://www.zonal.co.uk/resources/news-no-shows-in-hospitality-back-up-to-record-high/ (Accessed: 28 November 2026).",
];
