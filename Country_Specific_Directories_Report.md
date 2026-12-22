# B2B Platforms & Company Directories Research Report
## Scraping Sources for 13 African Countries

**Date:** November 16, 2026  
**Purpose:** Identify B2B platforms, company registries, and business directories for scraping company data from Nigeria, Egypt, Algeria, South Africa, Ethiopia, Tanzania, Côte d'Ivoire, Mali, Ghana, The Gambia, Uganda, Guinea-Bissau, and Sudan.

---

## Table of Contents

1. [Pan-African & Global B2B Platforms](#1-pan-african--global-b2b-platforms)
2. [Agriculture-Specific Directories](#2-agriculture-specific-directories)
3. [Country-by-Country Analysis](#3-country-by-country-analysis)
   - [Nigeria](#31-nigeria)
   - [Egypt](#32-egypt)
   - [Algeria](#33-algeria)
   - [South Africa](#34-south-africa)
   - [Ethiopia](#35-ethiopia)
   - [Tanzania](#36-tanzania)
   - [Côte d'Ivoire (Ivory Coast)](#37-côte-divoire-ivory-coast)
   - [Mali](#38-mali)
   - [Ghana](#39-ghana)
   - [The Gambia](#310-the-gambia)
   - [Uganda](#311-uganda)
   - [Guinea-Bissau](#312-guinea-bissau)
   - [Sudan](#313-sudan)
4. [Priority Recommendations](#4-priority-recommendations)
5. [Scraping Strategy Notes](#5-scraping-strategy-notes)

---

## 1. Pan-African & Global B2B Platforms

These platforms cover multiple African countries and are the most efficient starting points for bulk data collection.

### Tier 1 — High Value (Large coverage, structured data)

| Platform | URL | Coverage | Est. Listings | Data Quality | Scrapability |
|----------|-----|----------|---------------|-------------|-------------|
| **Kompass** | https://gb.kompass.com/ | 70+ countries incl. Algeria, Egypt, South Africa, Morocco, Tunisia | 57M+ globally | High — verified B2B data with 67 sectors | Medium — paginated, some data behind login |
| **Dun & Bradstreet** | https://www.dnb.com/business-directory/ | All 13 countries | Millions globally | High — financial + contact data | Low — heavy paywall, paginated profiles |
| **OpenCorporates** | https://opencorporates.com/ | Registry data from multiple African countries | Varies per country | High — official registry source | Medium — API available (rate-limited) |
| **InfobelPRO** | https://www.infobelpro.com/ | Egypt (289K), Ethiopia (1.3M), SA, Mali (46K), Gambia (3.3K), Sudan (2.8K) | Millions across Africa | High — registry-sourced | Low — paid data product, samples only |
| **CompanyData** | https://companydata.com/ | Ghana (1.4M), Ethiopia (1.3M), Algeria (200K+), SA (6.6M) | Multi-million | Medium-High — registry-sourced | Medium — free search, paid export/API |

### Tier 2 — Medium Value (Africa-focused directories)

| Platform | URL | Coverage | Est. Listings | Data Quality | Scrapability |
|----------|-----|----------|---------------|-------------|-------------|
| **Afrikta** | https://afrikta.com/ | All 54 African countries | Varies per country | Medium — self-listed businesses | High — public HTML pages, categorized |
| **Africa Business Directory** | https://directory.africa-business.com/ | Multiple African countries | Thousands | Medium — includes importers/exporters | High — categorized, public pages |
| **AllBusiness.Africa** | https://allbusiness.africa/ | Pan-African | 70+ pages of listings | Medium | High — paginated, publicly accessible |
| **Africa2Trust** | https://www.africa2trust.com/ | Multiple African countries | Growing | Medium — verified over time | High — public marketplace |
| **AfriConnect** | https://www.africonnect.africa.com/ | 50+ countries | 10K+ suppliers claimed | Medium | Medium |
| **ProdAfrica** | https://maps.prodafrica.com/ | 16 major African nations | Unknown | Medium — AfCFTA trade focus | Medium |
| **Africa Business Pages** (via Datarade) | https://datarade.ai/data-providers/africa-business-pages | 54 countries | Unknown | Medium | Low — commercial data product |

### Tier 3 — Global B2B Marketplaces (with African sellers)

| Platform | URL | African Coverage | Notes |
|----------|-----|-----------------|-------|
| **Alibaba** | https://www.alibaba.com/ | Suppliers from Nigeria, SA, Egypt, Ghana, others | Very large; filter by country |
| **TradeKey** | https://www.tradekey.com/ | 700K+ members globally, African coverage | RFQ-focused B2B marketplace |
| **Go4WorldBusiness** | https://www.go4worldbusiness.com/ | Global buyers/suppliers | Limited African listings |
| **B2BMAP** | https://b2bmap.com/ | Nigeria, Egypt, Mali, others | Free listings, manufacturers focus |
| **Explee** | https://explee.com/ | Egypt (201K), Guinea-Bissau (518), Sudan (9K) | Combined data from multiple sources |

---

## 2. Agriculture-Specific Directories

| Platform | URL | Coverage | Notes |
|----------|-----|----------|-------|
| **Tridge** | https://dir.tridge.com/ | 141 countries, 1,300+ products, 26K+ verified suppliers | SA has 5,391 agri-food listings; filter by country and product |
| **Africa Agribusiness Directory** | https://www.africaagridirectory.com/ | 9 countries (Ghana, Kenya, Nigeria, Senegal, etc.) | Gates Foundation-funded; SME-focused; 14 business types |
| **Agri4Africa** | https://agri4africa.com/company-directory/ | Mostly South Africa | Equipment and input suppliers |
| **PotatoPro** | https://www.potatopro.com/ | Global, including Nigeria, SA, Tanzania | Niche — potato sector only |
| **DALRRD Export Directories (SA)** | https://old.dalrrd.gov.za/ | South Africa | Fresh Food Trade SA, Food & Bev Trade SA, Wine Trade SA |
| **BusinessList.com.ng (Farming)** | https://businesslist.com.ng/category/farming/ | Nigeria | 2,511 farming companies |
| **NigeriaGalleria Agro-Allied** | https://nigeriagalleria.com/ | Nigeria | Static pages: fertilizer, equipment, seeds, agro-services |

---

## 3. Country-by-Country Analysis

---

### 3.1 Nigeria 🇳🇬

**Language:** English

#### Official Registry
| Source | URL | Notes |
|--------|-----|-------|
| **CAC Public Search** | https://search.cac.gov.ng/ or https://pre.cac.gov.ng/ | Search by company name or RC/BN number. No bulk download available. Basic info only (name, number, status). Directors/shareholders not shown. |
| **CAC Beneficial Ownership Register** | https://bor.cac.gov.ng/ | JSON/BODS format via ESB gateway — persons with significant control, not general company list |

#### Business Directories
| Source | URL | Est. Listings | Scrapability |
|--------|-----|---------------|-------------|
| **BusinessList.com.ng** | https://businesslist.com.ng/ | 2,511 farming; many other categories | **HIGH** — paginated HTML, categorized, public |
| **NigeriaGalleria** | https://nigeriagalleria.com/ | Thousands (static pages) | **HIGH** — simple HTML tables with contacts |
| **Finelib** | https://www.finelib.com/ | Thousands | **HIGH** — categorized, self-listed |
| **9jaDirectory** | https://www.9jadirectory.org/ | Unknown | Medium — blog-style |
| **InfobelPRO Nigeria** | https://www.infobelpro.com/companies/nigeria/ | 5,055 agri-businesses (paid) | Low — paid |

#### Data Quality: **Medium-High** — CAC is authoritative but limited. BusinessList and NigeriaGalleria are good secondary sources.

---

### 3.2 Egypt 🇪🇬

**Language:** Arabic / English

#### Official Registry
| Source | URL | Notes |
|--------|-----|-------|
| **GAFI Commercial Registry** | https://www.gafi.gov.eg/ | Primary source for commercial registrations. Commercial databases draw from this. |

#### Business Directories
| Source | URL | Est. Listings | Scrapability |
|--------|-----|---------------|-------------|
| **EgyptYello** | https://www.egyptyello.com/ | 108,248 companies | **HIGH** — searchable, categorized, contacts |
| **B2B Directory Egypt** | https://b2b-drirectory.com/ | Thousands | **HIGH** — factory/supplier/company sections |
| **MISR Egyptian Companies Dir.** | Published since 1998 | Annual updates | Medium — may require purchase |
| **BSC-Egypt (Kompass)** | http://www.bsc-egypt.com/ | Part of Kompass network | Medium — structured B2B data |
| **B2BMAP Egypt** | https://b2bmap.com/egypt | Thousands | **HIGH** — free listings |
| **eArabicMarket Egypt** | http://egypt.earabicmarket.com/ | Unknown | Medium |
| **InfobelPRO Egypt** | https://www.infobelpro.com/b2b-data/egypt | 289K companies | Low — paid |
| **CompanyData Egypt** | https://companydata.com/database/company-database-egypt/ | 288,629 entities | Low — paid, free sample available |

#### Data Quality: **High** — EgyptYello and B2B Directory are excellent free sources. GAFI is the authoritative backend.

---

### 3.3 Algeria 🇩🇿

**Language:** French / Arabic

#### Official/Semi-Official
| Source | URL | Notes |
|--------|-----|-------|
| **El Mouchir (CACI)** | https://elmouchir.caci.dz/ | Run by Algerian Chamber of Commerce & Industry. 700+ activities. Arabic/French/English. Also sells prospect lists. |

#### Business Directories
| Source | URL | Est. Listings | Scrapability |
|--------|-----|---------------|-------------|
| **Prospecta** | https://prospecta-dz.com/fr/entreprises | 253,000 companies | **HIGH** — free, searchable by name/wilaya/sector, public profiles |
| **Pages Jaunes Algérie** | https://pagesjaunes-dz.com/ | 50,000+ companies | **HIGH** — yellow pages format, categorized |
| **AnnuaireCI / Annugate** | https://www.annugate.com/ | Unknown | Medium — B2B directory |
| **Anueci** | Not Algeria (Côte d'Ivoire) | — | — |
| **AlgeriaYP** | https://www.algeriayp.com/ | 13,000 companies | **HIGH** — since 2009, categorized |
| **Archive DZ** | https://www.archive-dz.com/ | 8,680 companies | **HIGH** — public listings |
| **Algeria Business** | https://www.algeriabusiness.info/ | Unknown | Medium — searchable by name/wilaya |
| **CompanyData Algeria** | https://companydata.com/directory/algeria/ | 200K+ | Low — paid |

#### Data Quality: **High** — Prospecta and El Mouchir are excellent. Prospecta has 253K records with free public access — best single source for Algeria.

---

### 3.4 South Africa 🇿🇦

**Language:** English

#### Official Registry
| Source | URL | Notes |
|--------|-----|-------|
| **CIPC eServices** | https://www.cipc.co.za/ | National company register. Search by name/number/directors. Login may be required. |
| **BizPortal** | https://www.bizportal.gov.za/ | CIPC's business portal — registration and search |
| **CIPC APIVerse** | Developer portal (upcoming) | Read-only API endpoints — unverified if launched |

#### Business Directories
| Source | URL | Est. Listings | Scrapability |
|--------|-----|---------------|-------------|
| **SA Company** | https://www.sacompany.co.za/ | CIPC-sourced data | Medium — refreshed regularly |
| **Lexis SACompany** | https://www.lexisnexis.com/en-za/ | CIPC-sourced | Low — commercial/paid |
| **CompanyData SA** | https://companydata.com/ | 6.6M business records | Low — paid API/CSV |
| **InfobelPRO SA** | https://www.infobelpro.com/ | 222,600 agri records | Low — paid |
| **DALRRD Export Directories** | https://old.dalrrd.gov.za/ | Fresh Food, Food & Bev, Wine exporters | Medium — PDF directories |
| **FERTASA Members** | https://fertasa.co.za/member-directory/ | Agricultural chemical/fertilizer firms | **HIGH** — public member list |
| **Tridge SA** | https://dir.tridge.com/ | 5,391 agri-food results | Medium — login for full profiles |

#### Data Quality: **Very High** — CIPC is comprehensive (6.6M+ entities). Multiple high-quality secondary sources. Note: CIPC had a data breach in March 2024.

---

### 3.5 Ethiopia 🇪🇹

**Language:** Amharic / English

#### Official/Semi-Official
| Source | URL | Notes |
|--------|-----|-------|
| **ECCSA Member Portal** | https://members.ethiopianchamber.com/ | Searchable verified member directory. 150+ registered member businesses. Sector associations for exporters (horticulture, meat, pulses, oilseeds, spices, leather). |
| **AACCSA (Addis Ababa Chamber)** | https://addischamber.com/ | Business directory, export documentation support |
| **Ethiopian Business Directory App** | 5th Edition (Android) | ECCSA-published mobile app |

#### Business Directories
| Source | URL | Est. Listings | Scrapability |
|--------|-----|---------------|-------------|
| **AddisBiz** | https://addisbiz.com/business-directory/ | 30,000+ companies | **HIGH** — contacts, categorized, public |
| **Ethyp (Ethiopia YP)** | https://www.ethyp.com/ | 19,556 companies | **HIGH** — yellow pages format |
| **EthioFind** | https://ethiofind.com/ | Unknown | **HIGH** — searchable directory |
| **Hulunem** | https://hulunem.com/ | Unknown | **HIGH** — public listings |
| **Ezega Business Guide** | https://businessguide.ezega.com/ | Self-listed | Medium |
| **2Merkato** | https://www.2merkato.com/ | Exporters guide | Medium — news + directory |
| **InfobelPRO Ethiopia** | https://www.infobelpro.com/b2b-data/ethiopia | 1.3M companies | Low — paid |
| **CompanyData Ethiopia** | https://companydata.com/ | 1.27M entities | Low — paid, free search |

#### Data Quality: **Medium** — No official government registry portal found. AddisBiz and Ethyp are the best free sources. ECCSA is the most authoritative for member companies.

---

### 3.6 Tanzania 🇹🇿

**Language:** Swahili / English

#### Official Registry
| Source | URL | Notes |
|--------|-----|-------|
| **BRELA ORS** | https://ors.brela.go.tz/ | Free public search by business name or company number. No registration needed. Covers entities registered/updated through ORS. |
| **BRELA ORS Public Search** | https://ors.brela.go.tz/orsreg/searchbusinesspublic | Direct search page |
| **BRELA BOS** | Login required | Full documents, extracts, certificates — paid (TZS 5,000–30,000) |

#### Business Directories
| Source | URL | Est. Listings | Scrapability |
|--------|-----|---------------|-------------|
| **brela-tz.org (older pages)** | https://www.brela-tz.org/ | 981+ pages of companies | **HIGH** — paginated HTML, includes struck-off entities |
| **YP Tanzania** | Various | Unknown | Medium |
| **Dun & Bradstreet Tanzania** | https://www.dnb.com/...tz.html | Agriculture/food categories | Low — paid profiles |
| **Tridge Tanzania** | https://dir.tridge.com/ | Nuts/seeds and other agri suppliers | Medium |
| **Apify Tanzania Actor** | https://apify.com/mansalabs/tanzania-company-lookup | ~156,000 companies (structured) | **HIGH** — pre-built scraper |

#### Data Quality: **Medium-High** — BRELA ORS is official and free. The brela-tz.org older pages are highly scrapable. Apify actor provides pre-structured data.

---

### 3.7 Côte d'Ivoire (Ivory Coast) 🇨🇮

**Language:** French

#### Official/Semi-Official
| Source | URL | Notes |
|--------|-----|-------|
| **Annuaire IDU (CEPICI)** | https://annuaireidu.ci/ | Official — hosts all companies registered with CEPICI (investment promotion agency). 200,000+ companies claimed. |

#### Business Directories
| Source | URL | Est. Listings | Scrapability |
|--------|-----|---------------|-------------|
| **AnnuaireCI** | https://annuaireci.com/ | 40,000+ verified companies | **HIGH** — searchable, contacts, hours, addresses |
| **Anueci** | https://anueci.com/ | 74,000+ entries (Abidjan: 72K, Bouaké: 2K) | **HIGH** — community-edited, corrections welcome |
| **Pratik** | https://pratik-ci.com/annuaire | 45,000+ professionals/companies | **HIGH** — categorized directory |
| **Yelloci** | https://www.yelloci.com/ | 11,515 company contacts | **HIGH** — admin-verified listings |
| **Afronex CI** | https://www.afronex.com/entreprises/pays/ci | 120 companies | Low — very small |

#### Data Quality: **High** — Annuaire IDU is the most authoritative (CEPICI-linked). AnnuaireCI and Anueci provide excellent coverage with public access. This is one of the best-covered francophone countries.

---

### 3.8 Mali 🇲🇱

**Language:** French

#### Business Directories
| Source | URL | Est. Listings | Scrapability |
|--------|-----|---------------|-------------|
| **MaliAtlas** | https://maliatlas.com/directory | Large (945 pharmacies, 506 consulting, etc.) | **HIGH** — categorized, Bamako + regions |
| **MaliYP** | https://www.maliyp.com/ | 6,088 verified companies | **HIGH** — admin-verified, since 2009 |
| **MaliPro** | https://annuairemali.com/ | 46 referenced companies (28 sectors) | Medium — small but verified |
| **InfobelPRO Mali** | https://www.infobelpro.com/companies/mali | 46,487 registered companies | Low — paid, registry-sourced |
| **Afrikta Mali** | https://afrikta.com/listing-locations/mali/ | Small | Medium |
| **B2BMAP Mali** | https://b2bmap.com/mali/companies | Manufacturers/suppliers focus | Medium |

**Official Registry:** Not found online. The **Conseil national du patronat du Mali (CNPM)** is the national employers' body but no public registry was discovered.

#### Data Quality: **Medium** — MaliAtlas and MaliYP are the best free sources. No official government registry found online.

---

### 3.9 Ghana 🇬🇭

**Language:** English

#### Official Registry
| Source | URL | Notes |
|--------|-----|-------|
| **Registrar General's Department (RGD)** | https://egovonline.gegov.gov.gh/ | Name search available but login may be required |
| **Office of Registrar of Companies (ORC)** | https://orc.gov.gh/ | Name search, entity info, annual returns. Handles company side per Companies Act 2018. |
| **data.gov.gh (RGD datasets)** | https://data.gov.gh/group/register-general | Sample business records with names, numbers, TINs, locations — NOT full register |

#### Business Directories
| Source | URL | Est. Listings | Scrapability |
|--------|-----|---------------|-------------|
| **GhanaYello** | https://ghanayello.com/ | Thousands (digital Yellow Pages) | **HIGH** — categorized, searchable |
| **Yellow Pages Ghana** | https://yellowpages.com.gh/ | Thousands | **HIGH** — traditional format |
| **African Partner Pool (APP)** | https://app.africa/ | ~1,000 registered suppliers | Medium — newer platform |
| **CompanyData Ghana** | https://companydata.com/ | 1.4M businesses | Low — paid, free search |
| **GEPA (Export Promotion)** | https://www.gepaghana.org/ | Export-focused | Medium — check for member directory |
| **GIPC** | https://www.gipc.gov.gh/ | Investment promotion | No company directory found |

#### Data Quality: **Medium-High** — ORC/RGD are authoritative but access is limited. GhanaYello and data.gov.gh samples are good free starting points.

---

### 3.10 The Gambia 🇬🇲

**Language:** English

#### Official Registry
| Source | URL | Notes |
|--------|-----|-------|
| **Ministry of Justice Companies Division** | Single Window Business Registry | Largely undigitized. Limited public-facing search. In-person or agent for certified docs. |
| **MOTIE (Registrar of Companies)** | https://mci.gov.gm/ or https://gbos.gm/ | Companies Act 2013. Online search limited, account may be needed. |

#### Business Directories
| Source | URL | Est. Listings | Scrapability |
|--------|-----|---------------|-------------|
| **AccessGambia** | https://www.accessgambia.com/business.html | Hundreds | **HIGH** — categorized, public |
| **Xippia Gambia** | https://xippia-gambia.com/ | Small | **HIGH** — yellow pages format |
| **Afrikta Gambia** | https://afrikta.com/listing-locations/gambia/ | Small (Banjul focus) | Medium |
| **InfobelPRO Gambia** | https://www.infobelpro.com/b2b-data/gambia | 3,300 companies | Low — paid |

#### Data Quality: **Low** — Very limited digital presence. Registry is largely undigitized. AccessGambia is the best free source but coverage is thin. **This is the hardest country in the list to scrape.**

---

### 3.11 Uganda 🇺🇬

**Language:** English

#### Official Registry
| Source | URL | Notes |
|--------|-----|-------|
| **URSB eRegistry** | https://eregistry.ursb.go.ug/ | Official portal. Search Non-Individuals Register (companies, business names, NGOs, SACCOs). |
| **URSB OBRS** | https://obrs.ursb.go.ug/search | Company record search |
| **Namecheck Uganda** | https://namecheck.ug/ | Third-party URSB API wrapper for name checks |

#### Business Directories
| Source | URL | Est. Listings | Scrapability |
|--------|-----|---------------|-------------|
| **OpenCorporates Uganda** | https://opencorporates.com/registers/267 | URSB data indexed | Medium — API rate-limited, open data score 20/100 |
| **Uganda YP** | Various | Unknown | Medium |
| **Afrikta Uganda** | https://afrikta.com/listing-locations/uganda/ | Small | Medium |

#### Data Quality: **Medium** — URSB is official and has online search. Name search may not be free. Director/shareholder data not freely available.

---

### 3.12 Guinea-Bissau 🇬🇼

**Language:** Portuguese

#### Official Registry
**Not found online.** No official government business registry portal discovered.

#### Business Directories
| Source | URL | Est. Listings | Scrapability |
|--------|-----|---------------|-------------|
| **Dun & Bradstreet Guinea-Bissau** | https://www.dnb.com/...gw.html | ~29 manufacturing companies in Bissau | Low — paid profiles |
| **Explee Guinea-Bissau** | https://explee.com/b2b-database/locations/guinea-bissau | 518 companies | Low — paid |
| **GlobalDatabase** | https://www.globaldatabase.com/guinea-bissau-companies-database | 734 companies | Low — paid |
| **Techsalerator** | https://www.techsalerator.com/ | 1,988 active companies claimed | Low — paid |
| **Africa2Trust Guinea-Bissau** | https://www.africa2trust.com/ | Growing | **HIGH** — free marketplace |
| **BizPages Guinea-Bissau** | https://bizpages.org/countries--GW--Guinea-Bissau | Small | **HIGH** — public, self-listed |
| **Info-Clipper Guinea-Bissau** | https://www.info-clipper.com/.../guinea-bissau.gw/ | Browsable | Medium |
| **Wikipedia: List of companies** | https://en.wikipedia.org/wiki/List_of_companies_of_Guinea-Bissau | Notable only | Reference |

#### Data Quality: **Very Low** — Smallest economy in the list. No official online registry. Maximum ~2,000 companies exist per one vendor claim. **Second hardest country to scrape.**

---

### 3.13 Sudan 🇸🇩

**Language:** Arabic / English

#### Official Registry
**Not found online.** No official Sudanese government company registry portal discovered. (Note: ongoing conflict may affect digital infrastructure.)

#### Business Directories
| Source | URL | Est. Listings | Scrapability |
|--------|-----|---------------|-------------|
| **SudanYP** | https://www.sudanyp.com/ | 1,201 companies | **HIGH** — categorized, browsable |
| **Sudan Business** | https://sudanbusiness.africa/ | Curated listings (major firms) | **HIGH** — public directory |
| **SooPage Sudan** | https://sdn.soopage.com/ | 656+ companies | Medium |
| **Afrikta Sudan** | https://afrikta.com/listing-locations/sudan/ | Khartoum/Omdurman/Port Sudan | Medium |
| **eArabicMarket Sudan** | http://sudan.earabicmarket.com/ | Unknown | Medium |
| **InfobelPRO Sudan** | https://www.infobelpro.com/b2b-data/sudan | 2,800 companies | Low — paid |
| **Explee Sudan** | https://explee.com/b2b-database/locations/sudan | 9,000+ companies | Low — paid |
| **GlobalDatabase Sudan** | https://www.globaldatabase.com/sudan-companies-database | 1,141 records | Low — paid |

#### Data Quality: **Low** — No official registry found online. Conflict situation limits data availability. SudanYP is the best free source.

---

## 4. Priority Recommendations

### Best Free Sources by Country (for Scraping)

| Country | #1 Source | #2 Source | #3 Source |
|---------|-----------|-----------|-----------|
| **Nigeria** | BusinessList.com.ng (2,500+ farming) | NigeriaGalleria (categorized) | CAC Public Search (official) |
| **Egypt** | EgyptYello (108K) | B2B Directory Egypt | B2BMAP Egypt |
| **Algeria** | Prospecta (253K!) | El Mouchir/CACI (official) | Pages Jaunes DZ (50K) |
| **South Africa** | CIPC eServices (official) | FERTASA Members (agri) | Tridge SA (5K agri) |
| **Ethiopia** | AddisBiz (30K) | Ethyp (19.5K) | ECCSA Members (official) |
| **Tanzania** | BRELA ORS (official) | brela-tz.org pages (paginated) | Apify actor (156K structured) |
| **Côte d'Ivoire** | Annuaire IDU (200K, CEPICI) | AnnuaireCI (40K verified) | Anueci (74K) |
| **Mali** | MaliAtlas (categorized) | MaliYP (6K verified) | InfobelPRO (46K, paid) |
| **Ghana** | GhanaYello (thousands) | ORC Name Search | data.gov.gh samples |
| **The Gambia** | AccessGambia (hundreds) | Xippia Gambia | InfobelPRO (3.3K, paid) |
| **Uganda** | URSB eRegistry (official) | OpenCorporates Uganda | Afrikta Uganda |
| **Guinea-Bissau** | Africa2Trust | BizPages | Explee (518, paid) |
| **Sudan** | SudanYP (1.2K) | Sudan Business | Afrikta Sudan |

### Top 5 Platforms for Cross-Country Scraping

1. **Afrikta** — Covers all 13 countries, public HTML, categorized. Best starting point for multi-country scrape.
2. **Kompass** — Structured B2B data, 67 sectors. Covers Algeria, Egypt, South Africa (possibly more).
3. **Tridge** — Agricultural focus, 141 countries, verified suppliers. Perfect for agri-business specifically.
4. **Dun & Bradstreet** — All 13 countries, detailed data. Heavily paywalled but directory pages are browsable.
5. **CompanyData** — Registry-sourced data for multiple countries. Free search, paid export.

---

## 5. Scraping Strategy Notes

### Technical Considerations

- **Pagination:** Most directories use page-based pagination (e.g., `?page=1`, `?page=2`). Build paginated scrapers.
- **Rate Limiting:** Official registries (CAC, CIPC, BRELA, URSB) will likely rate-limit. Use delays between requests.
- **Login Walls:** CIPC, URSB, RGD (Ghana) may require account creation for search access.
- **Language:** Algeria, Côte d'Ivoire, Mali directories are primarily in French. Guinea-Bissau is Portuguese. Sudan/Egypt have Arabic content. Ensure your scraper handles UTF-8 and right-to-left text.
- **Anti-Scraping:** Larger commercial sites (D&B, Kompass, InfobelPRO) have anti-scraping measures. Focus on smaller local directories first.

### Legal Considerations

- Always check each site's `robots.txt` and Terms of Service before scraping.
- Official government registries (CAC, CIPC, BRELA, URSB, ORC) contain public records but may have usage restrictions.
- Commercial databases (InfobelPRO, CompanyData, D&B) explicitly prohibit scraping — use their APIs or purchase data.
- GDPR-like regulations may apply in some countries (South Africa's POPIA, for example).

### Recommended Scraping Priority Order

1. **Phase 1 — High-yield free sources:** Prospecta (Algeria 253K), EgyptYello (108K), Annuaire IDU (CI 200K), AnnuaireCI (CI 40K), AddisBiz (Ethiopia 30K), Ethyp (19.5K), BRELA pages (Tanzania), BusinessList.com.ng (Nigeria)
2. **Phase 2 — Pan-African platforms:** Afrikta (all countries), Africa Business Directory, AllBusiness.Africa, Tridge (agri-specific)
3. **Phase 3 — Official registries:** CAC (Nigeria), CIPC (SA), BRELA ORS (Tanzania), URSB (Uganda), ORC (Ghana)
4. **Phase 4 — Smaller/harder countries:** MaliAtlas/MaliYP (Mali), AccessGambia (Gambia), SudanYP (Sudan), Africa2Trust (Guinea-Bissau)
5. **Phase 5 — Commercial data purchase:** InfobelPRO, CompanyData, or Explee for gap-filling where scraping is insufficient

---

## Summary Statistics

| Country | Est. Scrapable Companies (Free) | Difficulty | Key Source |
|---------|--------------------------------|------------|------------|
| Nigeria | 5,000–10,000 | Medium | BusinessList + NigeriaGalleria |
| Egypt | 100,000+ | Easy | EgyptYello |
| Algeria | 250,000+ | Easy | Prospecta |
| South Africa | 10,000–50,000 | Medium | CIPC + directories |
| Ethiopia | 30,000–50,000 | Easy | AddisBiz + Ethyp |
| Tanzania | 10,000–156,000 | Easy | BRELA + Apify actor |
| Côte d'Ivoire | 200,000+ | Easy | Annuaire IDU + AnnuaireCI |
| Mali | 6,000–10,000 | Medium | MaliAtlas + MaliYP |
| Ghana | 5,000–10,000 | Medium | GhanaYello + ORC |
| The Gambia | 500–3,000 | Hard | AccessGambia |
| Uganda | 5,000–10,000 | Medium | URSB eRegistry |
| Guinea-Bissau | 200–500 | Very Hard | Africa2Trust + BizPages |
| Sudan | 1,000–2,000 | Hard | SudanYP |

**Total estimated scrapable companies: 620,000 – 750,000+ (from free sources alone)**

---

*Report generated November 16, 2026. All URLs and company counts should be verified before scraping as they may change. Always check terms of service and robots.txt before automated data collection.*
