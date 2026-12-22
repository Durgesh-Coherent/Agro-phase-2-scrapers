# African B2B Platforms & Company Databases — Research Report

**Date:** November 16, 2026  
**Purpose:** Identify B2B platforms and databases for scraping company data from 13 African countries  
**Target Countries:** Nigeria, Egypt, Algeria, South Africa, Ethiopia, Tanzania, Côte d'Ivoire, Mali, Ghana, The Gambia, Uganda, Guinea-Bissau, Sudan

---

## Executive Summary

This report identifies **50+ platforms** across 7 categories where company data from the 13 target African countries can be sourced. The best options vary by country — **West Africa** (Nigeria, Ghana, The Gambia, Mali, Côte d'Ivoire, Guinea-Bissau) has the most directory options due to ECOWAS integration; **North Africa** (Egypt, Algeria) is well-served by French/Arabic-language directories; **East Africa** (Ethiopia, Tanzania, Uganda) has growing coverage; and **Southern Africa** (South Africa) has the deepest commercial data.

**Top recommended platforms for scraping (by category):**
1. **FinderAfrica** — 1M+ free listings, strongest in Uganda/Nigeria/Kenya/Tanzania
2. **BusinessList network** — 131K+ in Nigeria alone, structured data
3. **GoAfricaOnline** — 34 countries, free browsing, French + English
4. **Afrikta** — 24+ countries covering most target countries
5. **InfobelPRO** — 15.2M companies across 54 African markets (paid, API available)
6. **Yellow Pages country sites** — Free browsable directories for most target countries
7. **Kompass** — Global B2B directory with Algeria, Egypt, South Africa coverage

---

## Quick Reference: Platform Coverage by Country

| Platform | 🇳🇬 NG | 🇪🇬 EG | 🇩🇿 DZ | 🇿🇦 ZA | 🇪🇹 ET | 🇹🇿 TZ | 🇨🇮 CI | 🇲🇱 ML | 🇬🇭 GH | 🇬🇲 GM | 🇺🇬 UG | 🇬🇼 GW | 🇸🇩 SD | Free? |
|----------|--------|--------|--------|--------|--------|--------|--------|--------|--------|--------|--------|--------|--------|-------|
| FinderAfrica | ✅ 285K | ⚠️ | ⚠️ | ✅ 220K | ⚠️ | ✅ 96K | ⚠️ | ⚠️ | ⚠️ | ⚠️ | ✅ 142K | ⚠️ | ⚠️ | ✅ |
| GoAfricaOnline | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ | ❌ | ✅ | ✅ |
| Afrikta | ✅ | ✅ | ✅ | ❌ | ✅ | ✅ | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ | ✅ | ✅ |
| BusinessList | ✅ 131K | ✅ | ❌ | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ | ❌ | ✅ | ❌ | ❌ | ✅ |
| InfobelPRO | ✅ 642K | ✅ 289K | ✅ 213K | ✅ 6.7M | ✅ 1.3M | ✅ 245K | ✅ | ✅ | ✅ | ✅ 3.3K | ✅ | ⚠️ | ⚠️ | 💰 |
| Kompass | ⚠️ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | 💰 |
| YP Country Sites | ✅ | ✅ 108K | ⚠️ | ✅ 250K | ❌ | ❌ | ✅ 40K | ✅ | ✅ 35K | ❌ | ❌ | ❌ | ❌ | ✅ |
| Africa Bus. Dir. | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | 💰 |
| OpenCorporates | ⚠️ | ⚠️ | ⚠️ | ⚠️ | ⚠️ | ⚠️ | ⚠️ | ⚠️ | ⚠️ | ⚠️ | ⚠️ | ✅ | ✅ | ⚠️ |
| Alibaba.com | ✅ | ✅ | ✅ | ✅ | ⚠️ | ⚠️ | ⚠️ | ⚠️ | ✅ | ❌ | ⚠️ | ❌ | ❌ | ✅ |
| Tridge | ✅ | ✅ | ⚠️ | ✅ | ⚠️ | ✅ | ⚠️ | ⚠️ | ⚠️ | ❌ | ⚠️ | ❌ | ❌ | 💰 |

**Legend:** ✅ = Good coverage | ⚠️ = Limited/unconfirmed | ❌ = Not covered | 💰 = Paid

---

## Category 1: Pan-African B2B Directories

### 1.1 FinderAfrica
- **URL:** https://finderafrica.com
- **Countries:** Claims 54 countries; verified counts for Nigeria (285K+), South Africa (220K+), Uganda (142K+), Tanzania (96K+), Rwanda (54K+), Zambia (48K+)
- **Total Listings:** 1M+ claimed
- **Data Available:** Business name, address, star rating, category, verified/featured badge, WhatsApp/phone/email contact
- **Scrapability:** Free to browse, no signup required, paginated listings by country and category (190+ categories)
- **Access:** Free
- **Notes:** Strongest in East Africa (Uganda, Tanzania, Kenya). Coverage for smaller markets (Gambia, Guinea-Bissau, Mali) unconfirmed. Good pagination structure for scraping.

### 1.2 GoAfricaOnline
- **URL:** https://www.goafricaonline.com
- **Countries:** 34 countries including: Algeria, Côte d'Ivoire, Egypt, Ethiopia, Ghana, Mali, Nigeria, South Africa, Sudan, Tanzania, Togo, Uganda
- **Missing from targets:** The Gambia, Guinea-Bissau
- **Data Available:** Company profiles with name, industry category, city/country, professional profiles with job titles, company feeds
- **Scrapability:** Free to join and browse. Country-code URL structure (/dz/, /ci/, /gh/, etc.) makes per-country scraping straightforward
- **Access:** Free browsing, paid visibility packs
- **Notes:** Strong in Francophone Africa (Côte d'Ivoire, Mali, Algeria). Founded ~2012 in Togo. Bilingual (French + English). Claims 1.7M monthly page views.

### 1.3 Afrikta
- **URL:** https://afrikta.com
- **Countries:** 24 countries confirmed: Algeria, Angola, Benin, Botswana, Cameroon, DRC, Egypt, Ethiopia, Ghana, Ivory Coast, Kenya, Liberia, Madagascar, Mauritius, Morocco, Namibia, Nigeria, Rwanda, Senegal, Sudan, Tanzania, Togo, Tunisia, Uganda
- **Missing from targets:** South Africa, Mali, The Gambia, Guinea-Bissau
- **Data Available:** Contact details, photos, video, enquiry form per business
- **Scrapability:** Browsable by country and category. "Add a Business" option suggests free listings
- **Access:** Free browsing
- **Notes:** Good coverage of West and East African target countries. Verified entries.

### 1.4 Africa Business Directory (Africa B2B Club)
- **URL:** https://directory.africa-business.com
- **Countries:** Claims all 54 African countries
- **Total Listings:** ~12,757 records (based on pagination data)
- **Data Available:** Company name, category, country, contact details
- **Scrapability:** Paginated search results. Buyer database access requires payment
- **Access:** Free browsing; paid for buyer database and contact details
- **Notes:** Operating since 1990s. Includes Uganda importers directory (6,235 listings). Small but covers niche markets others miss.

### 1.5 Africa2Trust
- **URL:** https://africa2trust.com
- **Countries:** Claims 54 countries
- **Data Available:** Business directory with verified marketplace, jobs, investment listings
- **Scrapability:** Free directory, searchable by country and category
- **Access:** Free basic; premium verified marketplace
- **Notes:** Combines directory with marketplace features.

### 1.6 AllBusiness.Africa
- **URL:** https://allbusiness.africa
- **Countries:** 54 African countries
- **Total Listings:** 6,052–12,061 (growing)
- **Data Available:** Startups, SMEs, investors, corporates
- **Scrapability:** Paginated directory, filterable by type (SME, Government, etc.)
- **Access:** Free
- **Notes:** Small but growing. Good for startup/SME data.

### 1.7 Africa Yellow Pages Online
- **URL:** https://africayellowpagesonline.com
- **Countries:** Pan-African
- **Total Listings:** 250,000–300,000 claimed
- **Data Available:** Company listings with contact details
- **Scrapability:** B2B marketplace format with search
- **Access:** Free browsing
- **Notes:** Numbers vary across pages; verify before relying on them.

### 1.8 ProdAfrica
- **URL:** https://maps.prodafrica.com
- **Countries:** Pan-African
- **Data Available:** Verified company directory with market intelligence
- **Scrapability:** Browsable directory with map interface
- **Access:** Free browsing; consulting services paid
- **Notes:** Operating since 2016. Also offers pan-African B2B trade mapping.

### 1.9 Pladify
- **URL:** https://pladify.com
- **Countries:** 15+ countries
- **Total Listings:** ~810 verified companies
- **Data Available:** Verified business profiles
- **Scrapability:** Open-source directory
- **Access:** Free
- **Notes:** Small but all listings are verified. The only platform that describes its verification process in detail.

---

## Category 2: Country-Specific Business Directories

### NIGERIA 🇳🇬

| Directory | URL | Listings | Data Fields | Free? |
|-----------|-----|----------|-------------|-------|
| BusinessList.com.ng | businesslist.com.ng | 131,159 | Name, description, phone, WhatsApp, email, website, address, reg/VAT number, hours, social media | Browsing free; paid listings |
| NGContacts | ngcontacts.com | Claims 1M+ | Company profiles, executive contacts | Partially free; premium content locked |
| 6000Profiles | 6000profiles.com | 6,000 major companies | Contact details, profiles | 85% password-protected; Excel for sale |
| Finelib.com | finelib.com | Large | Business listings by industry and city across 36 states + FCT | Free browsing |
| NG-Check | ng-check.com | Unknown | Company name, contact, activity, directors | Free browsing |
| Bizfinder.com.ng | bizfinder.com.ng | Unknown | Company lists and contacts by state | Free browsing |
| SooPage Nigeria | nga.soopage.com | 31,774+ | Addresses and phone numbers | Free |
| **Official Registry: CAC** | Corporate Affairs Commission | All registered | Registration data | Paid search |

### EGYPT 🇪🇬

| Directory | URL | Listings | Data Fields | Free? |
|-----------|-----|----------|-------------|-------|
| EgyptYello | egyptyello.com | 108,248 | Searchable listings with contact info | Free browsing |
| Egypt Yellow Pages Online | egyptyponline.com | ~300,000 claimed | Company listings, B2B section | Free browsing |
| B2B Directory Egypt | b2b-drirectory.com | Factories/manufacturers | Contact details, Excel export | Subscription |
| B2BMAP Egypt | b2bmap.com/egypt | Suppliers/buyers | Trade platform | Free browsing |
| **Official Registry: GAFI** | General Authority for Free Zones & Investment | All registered | Commercial registry data | Paid access |

### ALGERIA 🇩🇿

| Directory | URL | Listings | Data Fields | Free? |
|-----------|-----|----------|-------------|-------|
| GoAfricaOnline Algeria | goafricaonline.com/dz | Unknown | Company profiles in French | Free browsing |
| ALGEX Exporters Directory | algeriaexporters.dz | Exporters only | Contact details, sectors | Free |
| Algeria.com Business | algeria.com/add-my-business | Growing | Business directory | Free |
| **Official Registry: CNRC** | Centre National du Registre du Commerce | All registered | Commercial register data | Unknown public access |

### SOUTH AFRICA 🇿🇦

| Directory | URL | Listings | Data Fields | Free? |
|-----------|-----|----------|-------------|-------|
| Yellosa | yellosa.co.za | 621,327 | Admin-verified profiles, reviews | Free browsing |
| SA Yellow Pages Online | southafricayellowpages.com | 250,000–300,000 | Company listings, B2B section | Free browsing |
| The Business Directory | thebusinessdirectory.co.za | Unknown | Business listings | Free listing |
| Business on View | businessonview.co.za | Unknown | Vetted listings | Free listing |
| Yellow Pages SA | yellowpages-south-africa.com | ~1,887 | Organisation listings | Free |
| **Official Registry: CIPC** | Companies and Intellectual Property Commission | 7.5M+ | Full registration data | Paid search |

### ETHIOPIA 🇪🇹

| Directory | URL | Listings | Data Fields | Free? |
|-----------|-----|----------|-------------|-------|
| EastAfricaTenders Ethiopia | eastafricatenders.com/ethiopia-businesses | Unknown | Manufacturer and service provider profiles | Free browsing |
| East Africa Business Link | eabusinesslink.com | Unknown | Multi-country business search | Free browsing |

### TANZANIA 🇹🇿

| Directory | URL | Listings | Data Fields | Free? |
|-----------|-----|----------|-------------|-------|
| FinderAfrica Tanzania | finderafrica.com (Tanzania) | 96,000+ | Name, address, category, contact | Free |
| East Africa Business Link | eabusinesslink.com | Unknown | Business search | Free |

### CÔTE D'IVOIRE 🇨🇮

| Directory | URL | Listings | Data Fields | Free? |
|-----------|-----|----------|-------------|-------|
| AnnuaireCI | annuaireci.com | 40,000+ | Addresses, phone numbers, hours | Free |
| Pratik CI | pratik-ci.com/annuaire | 45,000+ | Professional/business listings | Free |
| ShowroomAfrica CI | showroomafrica.com/ci | Unknown | Professional directory | Free |
| GoAfricaOnline CI | goafricaonline.com/ci | Unknown | Company profiles | Free |

### MALI 🇲🇱

| Directory | URL | Listings | Data Fields | Free? |
|-----------|-----|----------|-------------|-------|
| MaliAtlas | maliatlas.com/directory | Unknown | Address, phone, email, website (when available) | Free |
| AnnuaireMali (MaliPro) | annuairemali.com | ~46 listed | Business profiles | Free |
| Afrikta Mali | afrikta.com/listing-locations/mali | Unknown | Verified entries | Free |
| GoAfricaOnline Mali | goafricaonline.com/ml | Unknown | Company profiles in French | Free |

### GHANA 🇬🇭

| Directory | URL | Listings | Data Fields | Free? |
|-----------|-----|----------|-------------|-------|
| Yellow Pages Ghana | yellowpages.com.gh | 34,600–35,600 | Company listings, searchable | Free browsing |
| GhanaYello | ghanayello.com | Unknown | Traditional YP format | Free |
| BusinessGhana | businessghana.com | Unknown | Directory + news + tenders | Free |
| GhanaBusinessWeb | ghanabusinessweb.com | Unknown | Categorised listings | Free |

### THE GAMBIA 🇬🇲

| Directory | URL | Listings | Data Fields | Free? |
|-----------|-----|----------|-------------|-------|
| BizPages Gambia | bizpages.org/countries--GM--Gambia | Unknown | Business listings | Free |
| **Official Registry** | MOJ Single Window Business Registry | All registered | Corporate register data | Unknown |

### UGANDA 🇺🇬

| Directory | URL | Listings | Data Fields | Free? |
|-----------|-----|----------|-------------|-------|
| FinderAfrica Uganda | finderafrica.com (Uganda) | 142,000+ | Name, address, category, contact | Free |
| Africa B2B Club Uganda | africa-business.com/uganda | 6,235 | Company/importer listings | Partially free |
| EastAfricaTenders Uganda | eastafricatenders.com/businesses | Unknown | Business directory | Free |

### GUINEA-BISSAU 🇬🇼

| Directory | URL | Listings | Data Fields | Free? |
|-----------|-----|----------|-------------|-------|
| BizPages Guinea-Bissau | bizpages.org/countries--GW--Guinea-Bissau | ~22,694 legal companies | Business listings | Free |
| Explee | explee.com/b2b-database/locations/guinea-bissau | 518 | Company profiles | Paid |
| GlobalDatabase | globaldatabase.com/guinea-bissau-companies-database | 734 | Contact details, key employees | Paid |
| **Official Registry** | Center for Formalization of Enterprises | All registered | Company register | OpenCorporates score: 0/100 |

### SUDAN 🇸🇩

| Directory | URL | Listings | Data Fields | Free? |
|-----------|-----|----------|-------------|-------|
| GlobalDatabase Sudan | globaldatabase.com/sudan-companies-database | 1,141 | Contact details, key employees | Paid |
| Afrikta Sudan | afrikta.com (Sudan) | Unknown | Business listings | Free |
| GoAfricaOnline Sudan | goafricaonline.com (Sudan) | Unknown | Company profiles | Free |
| **Official Registry** | Ministry of Justice, Commercial Registrations | All registered | Company register | OpenCorporates score: 0/100 |

---

## Category 3: International B2B Platforms with African Coverage

### 3.1 Alibaba.com
- **URL:** https://www.alibaba.com
- **African Coverage:** Active in Nigeria, Egypt, South Africa, Ghana. Recently partnered with Kwik (Nigerian logistics) for exporter access. Active users from South Africa up 130% YoY, Egypt up 100%.
- **Data:** Supplier profiles, product listings, trade assurance status
- **Scrapability:** Searchable by country, category-filtered results. Anti-scraping measures likely in place.
- **Access:** Free to browse
- **Notes:** Primarily Chinese/Asian suppliers selling TO Africa. Limited African supplier base — most listings are import-oriented. Not ideal for scraping African companies specifically.

### 3.2 Kompass
- **URL:** https://www.kompass.com
- **African Coverage:** Country sites for Algeria, Egypt, Morocco, South Africa, Tunisia. 60M+ companies globally across 70+ countries.
- **Data:** Detailed B2B company profiles, industry classifications, executive contacts
- **Scrapability:** Free basic listings; detailed data requires paid plan
- **Access:** Freemium — limited free, paid for meaningful data
- **Notes:** Strongest for North Africa (Algeria, Egypt) and South Africa. Weak/absent for West and East African targets.

### 3.3 Tridge
- **URL:** https://www.tridge.com
- **African Coverage:** Local operations in Nigeria, South Africa, Tanzania, Kenya, Egypt
- **Total:** 74,000+ verified suppliers globally
- **Data:** Agricultural supplier profiles, trade data, market intelligence
- **Scrapability:** Search interface for finding suppliers. Subscription for full data.
- **Access:** Free basic search; paid subscription for full access
- **Notes:** Excellent for agricultural/food sector companies. Signed data exchange agreement with African Agricultural Chambers of Commerce.

### 3.4 Africonnect
- **URL:** https://africonnect.africa.com
- **Coverage:** Pan-African B2B trade platform
- **Total:** 10K+ suppliers claimed
- **Data:** Vetted supplier profiles
- **Access:** Free to browse
- **Notes:** Self-described as "Africa's Largest B2B Trade Platform." Claims all suppliers are vetted.

### 3.5 AWASAM
- **URL:** https://awasam.com
- **Coverage:** Pan-African agricultural export marketplace
- **Data:** Farmer, exporter, cooperative, processor, and buyer profiles
- **Access:** Free to list and browse
- **Notes:** Specifically focused on agricultural exports from Africa. Good for agribusiness sector.

### 3.6 Tradekama
- **URL:** https://tradekama.com (ProductHunt listing)
- **Coverage:** Africa-first B2B marketplace
- **Data:** Verified African supplier profiles
- **Access:** Unknown
- **Notes:** Newer platform connecting verified African suppliers with global buyers.

---

## Category 4: Commercial Data Providers (Paid Databases)

### 4.1 InfobelPRO ⭐ (Best coverage)
- **URL:** https://www.infobelpro.com
- **African Coverage:** 54 markets, 15.2M companies (29 markets browsable = 14.6M)
- **Key Countries:**
  - South Africa: 6.7M | Nigeria: 641.7K | Egypt: 289K | Algeria: 213K
  - Ethiopia: 1.3M | Tanzania: 245K | Gambia: 3.3K
- **Data:** 500+ attributes including firmographics, B2B contacts, VAT IDs, parent-subsidiary links, financial data
- **Delivery:** REST API, CSV/JSON bulk download, platform search
- **Pricing:** Custom quotes based on volume and use. Free sample available within 24 hours.
- **Notes:** Sources from official registries (CAC for Nigeria, GAFI for Egypt, CIPC for South Africa). Most comprehensive single source for African company data.

### 4.2 CompanyData.com
- **URL:** https://companydata.com
- **African Coverage:** South Africa (7.5M+), Egypt (288,629), Algeria (210,807)
- **Data:** Registry-based records with Excel/CSV download, API access
- **Pricing:** Custom lists from $0.386 per company (1,000 records minimum)
- **Notes:** Sources from official registries, tax authorities, and trade registers.

### 4.3 GlobalDatabase
- **URL:** https://www.globaldatabase.com
- **African Coverage:** South Africa (130,730), Tanzania (45,518), Sudan (1,141), Guinea-Bissau (734)
- **Data:** Contact details, key employees, 80+ data points
- **Pricing:** Custom
- **Notes:** Good for smaller markets where other providers have gaps.

### 4.4 Worldbox
- **URL:** https://worldbox.net
- **African Coverage:** 56% of African countries with complete registration details (growing). Full coverage: South Africa, Mauritius, Kenya, Nigeria.
- **Total:** 220M–500M+ globally
- **Data:** Registration details, financial records
- **Delivery:** API available
- **Notes:** Some records sourced by agents on the ground. Good for compliance/KYB use cases.

### 4.5 Dun & Bradstreet / D&B Hoovers
- **URL:** https://www.dnb.com
- **African Coverage:** South Africa, Kenya, Botswana, Namibia, Eswatini (via TransUnion Africa partnership)
- **Total:** 200M+ business records globally
- **Pricing:** $15,000+/yr estimated
- **Notes:** Enterprise-level. D-U-N-S numbers for verified entities. Very limited direct presence in most target countries.

### 4.6 Explee
- **URL:** https://explee.com
- **African Coverage:** Egypt (201K+), Guinea-Bissau (518)
- **Data:** Company profiles with location data
- **Notes:** Smaller provider, useful for specific markets.

### 4.7 BoldData
- **URL:** https://bolddata.nl
- **African Coverage:** Algeria and others
- **Data:** Company lists by country
- **Pricing:** Paid
- **Notes:** Netherlands-based data provider with African coverage.

---

## Category 5: Trade Promotion & Chamber of Commerce Databases

### 5.1 ECOWAS Business Directory
- **URL:** https://ecowasbusinessdirectory.org (note: domain was unreachable during research)
- **Countries:** 16 ECOWAS member states (Nigeria, Ghana, Côte d'Ivoire, Mali, The Gambia, Guinea-Bissau + others)
- **Data:** West African business listings
- **Notes:** Partnership with ECOWAS Commission and Africa Business Roundtable. Site may be defunct — domain returned DNS error.

### 5.2 ALGEX — Algerian Exporters Directory
- **URL:** algeriaexporters.dz
- **Countries:** Algeria only
- **Data:** Exporting companies with contact details
- **Access:** Free
- **Notes:** Official government trade promotion agency directory.

### 5.3 Ghana National Chamber of Commerce (TINET)
- **URL:** Via Ghana National Chamber of Commerce
- **Data:** Computerised database of 4,000+ importers, exporters, manufacturers
- **Notes:** Trade Information Network. Data may be dated.

### 5.4 Union of African Chambers of Commerce (UACCIAP)
- **URL:** https://uacciap.org
- **Coverage:** Pan-African through member chambers
- **Data:** African Business Directory service
- **Notes:** Operates through national member chambers. Coverage breadth unclear.

### 5.5 African Union Business Directory
- **URL:** Available as AU working document PDF
- **Coverage:** Chambers of commerce, investment promotion agencies, stock exchanges
- **Notes:** Institutional directory rather than company-level data.

### 5.6 Pan African Chamber of Commerce (PACCI)
- **URL:** Based in Addis Ababa
- **Coverage:** Works through national member chambers across Africa
- **Notes:** No searchable directory found. Useful for institutional contacts.

---

## Category 6: Industry-Specific Databases

### 6.1 Agriculture & Agribusiness

| Platform | URL | Coverage | Data | Access |
|----------|-----|----------|------|--------|
| Tridge | tridge.com | Nigeria, SA, Tanzania, Egypt, Kenya | Verified agricultural suppliers | Paid subscription |
| AWASAM | awasam.com | Pan-African | Farmers, exporters, cooperatives | Free |
| AgriFocus Africa | agrifocusafrica.com | Pan-African | Agribusiness directory, classifieds | Free |
| PotatoPro Africa | potatopro.com/all-companies/africa | Pan-African (potato sector) | Producers, supply chain companies | Free |
| Africa Business Dir. (Agriculture) | directory.africa-business.com | Pan-African | 252 agriculture records | Free |
| InfobelPRO (Agri filter) | infobelpro.com | SA: 222.6K; NG: 5,055 agri records | Firmographic + contact data | Paid |

### 6.2 Startups & Tech

| Platform | URL | Coverage | Data | Access |
|----------|-----|----------|------|--------|
| Briter Intelligence | briter.co | Pan-African + emerging markets | 19,808 companies, 15,556 deals, 87 sectors | Paid subscription |
| AllBusiness.Africa | allbusiness.africa | 54 countries | 6,052–12,061 startups, SMEs, investors | Free |
| Crunchbase | crunchbase.com | Global (Africa included) | Startup profiles, funding data | Freemium |

### 6.3 Construction

| Platform | URL | Coverage | Data | Access |
|----------|-----|----------|------|--------|
| L2B Africa | nxt.l2b.co.za | Africa | 68,870 construction companies | Paid |

---

## Category 7: Open Data & Registry Sources

### 7.1 OpenCorporates
- **URL:** https://opencorporates.com
- **African Coverage:** Very thin. Guinea-Bissau and Sudan registries listed but scored 0/100 for openness. South Africa marked as "historical/archive only."
- **API:** Available with key. Free for open data projects; paid for commercial use (£2,250+/yr).
- **Notes:** Not recommended as a primary source for African data. Coverage is minimal.

### 7.2 Fylings
- **URL:** Via IndieHackers
- **African Coverage:** Claims 1.57M African companies indexed
- **Access:** Free lookups, paid API
- **Notes:** Startup; claims unverified.

### 7.3 Official Company Registries

| Country | Registry | Notes |
|---------|----------|-------|
| Nigeria | Corporate Affairs Commission (CAC) | Primary source. Paid search. InfobelPRO sources from here. |
| Egypt | GAFI Commercial Registry | Multiple vendors source from here. Paid access. |
| Algeria | CNRC (Centre National du Registre du Commerce) | 2,136+ CNRC codes. Public search unclear. |
| South Africa | CIPC (Companies & Intellectual Property Commission) | 7.5M+ entities. Paid search/API. |
| Ethiopia | Federal Business Registration Agency | InfobelPRO claims 1.3M records sourced from here. |
| Tanzania | BRELA (Business Registrations and Licensing Agency) | Online search available. |
| Côte d'Ivoire | CEPICI / Guichet Unique | Investment and business registration. |
| Ghana | Registrar General's Department | Company search available. |
| The Gambia | MOJ Companies Division (Single Window Registry) | Limited public access. |
| Uganda | URSB (Uganda Registration Services Bureau) | Online search available. |
| Guinea-Bissau | Center for Formalization of Enterprises | Very limited access (OpenCorporates: 0/100). |
| Sudan | Ministry of Justice, Commercial Registrations | Very limited access (OpenCorporates: 0/100). |
| Mali | CNPI / API-Mali | Business registration but no known public database. |

---

## Category 8: Contact/Lead Generation Platforms (Sales-Oriented)

These platforms focus on B2B sales contacts rather than company directories, but contain useful African company data:

| Platform | African Coverage | Pricing | Notes |
|----------|-----------------|---------|-------|
| Apollo.io | Nigeria, SA strongest; Kenya, Ghana thinner | From $49/mo; free tier | Best single database for Nigeria/SA contacts |
| Cognism | SA and Nigeria | Custom | Phone-verified direct dials |
| Lusha | Nigeria, SA | From $49/mo; free tier | Low mobile hit rates for Africa |
| SalesIntel | Limited | Custom | Human-verified but fewer records |
| Hunter.io | Any domain | From $34/mo; free tier | Email discovery only, no phone |
| DataCaptive | SA, Nigeria, Egypt, Kenya | Custom | 2M+ verified contacts |

---

## Recommendations: Best Scraping Strategy by Country

### Tier 1: Well-Served Countries (Multiple good sources)

**🇳🇬 Nigeria** — Best sources: BusinessList.com.ng (131K structured), FinderAfrica (285K), InfobelPRO (642K paid), NGContacts, Finelib, SooPage (31K free)

**🇿🇦 South Africa** — Best sources: Yellosa (621K), FinderAfrica (220K), SA Yellow Pages (250K), InfobelPRO (6.7M paid), CIPC registry

**🇪🇬 Egypt** — Best sources: EgyptYello (108K), Egypt YP Online (300K), InfobelPRO (289K paid), GAFI registry

**🇬🇭 Ghana** — Best sources: Yellow Pages Ghana (35K), GhanaYello, BusinessGhana, GhanaBusinessWeb

### Tier 2: Moderate Coverage

**🇺🇬 Uganda** — Best sources: FinderAfrica (142K), Africa B2B Club (6K importers), EastAfricaTenders

**🇹🇿 Tanzania** — Best sources: FinderAfrica (96K), GlobalDatabase (45K paid), East Africa Business Link

**🇪🇹 Ethiopia** — Best sources: InfobelPRO (1.3M paid), EastAfricaTenders, East Africa Business Link

**🇩🇿 Algeria** — Best sources: InfobelPRO (213K paid), ALGEX exporters directory, GoAfricaOnline

**🇨🇮 Côte d'Ivoire** — Best sources: AnnuaireCI (40K), Pratik CI (45K), GoAfricaOnline, ShowroomAfrica

### Tier 3: Limited Coverage (Harder to scrape)

**🇲🇱 Mali** — Best sources: MaliAtlas, GoAfricaOnline, Afrikta. Very limited data available. AnnuaireMali has only ~46 listings.

**🇬🇲 The Gambia** — Best sources: BizPages, InfobelPRO (3.3K paid). Very small market with minimal directory presence.

**🇸🇩 Sudan** — Best sources: GlobalDatabase (1,141 paid), GoAfricaOnline, Afrikta. Political situation limits data availability.

**🇬🇼 Guinea-Bissau** — Best sources: BizPages (22K registry records), Explee (518 paid), GlobalDatabase (734 paid). Very limited free options.

---

## Recommended Scraping Priority Order

Based on data volume, accessibility, and coverage of target countries:

### Phase 1: Free, High-Volume Pan-African Directories
1. **FinderAfrica** — 1M+ listings, covers Nigeria/SA/Uganda/Tanzania well, free, good structure
2. **GoAfricaOnline** — 34 countries, covers most targets, well-structured URLs
3. **Afrikta** — 24 countries, good West/East Africa coverage
4. **Africa Yellow Pages Online** — 250K–300K listings
5. **AllBusiness.Africa** — Growing database of startups/SMEs

### Phase 2: Country-Specific Free Directories
6. **BusinessList.com.ng** (Nigeria — 131K)
7. **Yellosa.co.za** (South Africa — 621K)
8. **EgyptYello.com** (Egypt — 108K)
9. **Yellow Pages Ghana** (Ghana — 35K)
10. **AnnuaireCI.com** (Côte d'Ivoire — 40K)
11. **Pratik-CI.com** (Côte d'Ivoire — 45K)
12. **MaliAtlas.com** (Mali)
13. **BizPages.org** (Gambia + Guinea-Bissau)

### Phase 3: Industry & Trade Directories
14. **Tridge** (Agriculture — paid but verified)
15. **AWASAM** (Agriculture — free)
16. **AgriFocus Africa** (Agribusiness — free)
17. **ALGEX** (Algeria exporters — free government source)

### Phase 4: Paid Commercial Databases (if budget allows)
18. **InfobelPRO** — Best single source for all 13 countries (15.2M records, API access)
19. **CompanyData.com** — Good for Egypt, Algeria, South Africa
20. **GlobalDatabase** — Good for smaller markets (Sudan, Guinea-Bissau, Tanzania)
21. **Worldbox** — Good for compliance/verification use cases

---

## Legal & Ethical Notes

- **Always check Terms of Service** before scraping any platform. Many directories prohibit automated data collection.
- **Data Protection Laws:** South Africa (POPIA), Nigeria (NDPR/NDPA), Egypt (Data Protection Law 151/2020), Algeria (Law 18-07) all regulate personal data collection and processing.
- **Rate Limiting:** Use respectful scraping practices — delays between requests, respect robots.txt, don't overload servers.
- **Data Quality:** Self-reported listing counts from directories are marketing claims. Actual usable data will be lower. Always validate sample data before committing to a platform.
- **Currency:** Directory data can be stale. Cross-reference with multiple sources and verify critical contacts before use.

---

## Sources

- [FinderAfrica](https://finderafrica.com)
- [GoAfricaOnline](https://www.goafricaonline.com)
- [Afrikta](https://afrikta.com)
- [Africa Business Directory](https://directory.africa-business.com)
- [Africa2Trust](https://africa2trust.com)
- [AllBusiness.Africa](https://allbusiness.africa)
- [Africa Yellow Pages Online](https://africayellowpagesonline.com)
- [ProdAfrica](https://maps.prodafrica.com)
- [Pladify](https://pladify.com)
- [BusinessList.com.ng](https://www.businesslist.com.ng)
- [NGContacts](https://ngcontacts.com)
- [Finelib.com](https://www.finelib.com)
- [NG-Check](https://ng-check.com)
- [SooPage Nigeria](http://nga.soopage.com)
- [EgyptYello](https://www.egyptyello.com)
- [Egypt Yellow Pages Online](https://egyptyponline.com)
- [B2B Directory Egypt](https://b2b-drirectory.com)
- [ALGEX](https://www.algeriaexporters.dz)
- [AnnuaireCI](https://annuaireci.com)
- [Pratik CI](https://pratik-ci.com/annuaire)
- [MaliAtlas](https://maliatlas.com/directory)
- [AnnuaireMali](https://annuairemali.com)
- [Yellosa](https://www.yellosa.co.za)
- [SA Yellow Pages Online](https://southafricayellowpages.com)
- [Yellow Pages Ghana](https://yellowpages.com.gh)
- [EastAfricaTenders](https://eastafricatenders.com)
- [East Africa Business Link](https://www.eabusinesslink.com)
- [BizPages](https://bizpages.org)
- [Kompass](https://www.kompass.com)
- [Alibaba.com](https://www.alibaba.com)
- [Tridge](https://www.tridge.com)
- [Africonnect](https://africonnect.africa.com)
- [AWASAM](https://awasam.com)
- [InfobelPRO](https://www.infobelpro.com)
- [CompanyData.com](https://companydata.com)
- [GlobalDatabase](https://www.globaldatabase.com)
- [Worldbox](https://worldbox.net)
- [Dun & Bradstreet](https://www.dnb.com)
- [OpenCorporates](https://opencorporates.com)
- [Briter Intelligence](https://www.briter.co)
- [AgriFocus Africa](https://agrifocusafrica.com)
- [PotatoPro](https://www.potatopro.com)
- [Apollo.io](https://www.apollo.io)
- [SyncGTM Comparison](https://syncgtm.com/blog/best-b2b-database-sub-saharan-africa)
- [Destinali Directory Comparison](https://destinali.com/business-directories/african-business-directories-compared)
