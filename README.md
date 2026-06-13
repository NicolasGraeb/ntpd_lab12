# Lab 12 - Business Intelligence z Metabase

**Przedmiot:** Nowoczesne metody przetwarzania danych  
**Autor:** Nicolas Graeb

---

## Spis treści

1. [Zadanie 1 - Przygotowanie środowiska](#zadanie-1--przygotowanie-środowiska)
2. [Zadanie 2 - Ładowanie danych i połączenie z Metabase](#zadanie-2--ładowanie-danych-i-połączenie-z-metabase)
3. [Zadanie 3 - Pytania i wykresy](#zadanie-3--pytania-i-wykresy)
4. [Zadanie 4 - Dashboard](#zadanie-4--dashboard)
5. [Zadanie 5 - Wskaźniki, analiza i udostępnianie wyników](#zadanie-5--wskaźniki-analiza-i-udostępnianie-wyników)
6. [Podsumowanie](#podsumowanie)

---

## Zadanie 1 - Przygotowanie środowiska

### Cel

Skonfigurowałem lokalne środowisko analityczne składające się z hurtowni danych PostgreSQL oraz narzędzia BI Metabase, uruchomionych w kontenerach Docker.

### Konfiguracja

Środowisko opisuje plik `docker-compose.yml` w katalogu projektu:

```yaml
services:
  postgres:
    image: postgres
    environment:
      POSTGRES_PASSWORD: bi
      POSTGRES_DB: ntpd
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data

  metabase:
    image: metabase/metabase:latest
    ports:
      - "3000:3000"
    depends_on:
      - postgres

volumes:
  pgdata:
```

### Sposób uruchomienia

W katalogu projektu uruchomiłem kontenery poleceniem:

```bash
docker compose up -d
```

Sprawdzenie statusu:

```bash
docker compose ps
```

Oba kontenery powinny mieć status **Up** - PostgreSQL na porcie `5432`, Metabase na porcie `3000`.

### Wersje użytych obrazów

| Usługa    | Obraz Docker              | Wersja                          |
|-----------|---------------------------|---------------------------------|
| PostgreSQL | `postgres:latest`        | **18.0** (Debian 18.0-1.pgdg13+3) |
| Metabase  | `metabase/metabase:latest` | **v0.61.3.3** (build `a401fed`) |

> **Uwaga:** Tag `latest` pobiera najnowszą wersję obrazu w momencie pierwszego `docker pull`. Wersje podane w tabeli pochodzą z mojego lokalnego środowiska uruchomionego w czerwcu 2026.

### Weryfikacja Metabase

1. Otworzyłem przeglądarkę pod adresem [http://localhost:3000](http://localhost:3000).
2. Przy pierwszym uruchomieniu przeszedłem kreator konfiguracji i utworzyłem **konto administratora** Metabase.
3. Potwierdziłem, że interfejs webowy ładuje się poprawnie i jest gotowy do dodawania źródeł danych.

<!-- TODO: wklej zrzut ekranu ekranu logowania / głównego widoku Metabase -->
![Metabase logowanie](screen/zad1_admin.png)
![Metabase panel](screen/zad1_panel.png)


---

## Zadanie 2 - Ładowanie danych i połączenie z Metabase

### Cel

Załadowałem dane sprzedażowe do PostgreSQL i podłączyłem je jako źródło danych w Metabase.

### Zestaw danych

Wykorzystałem plik `data/supermarket_sales.csv` - dane transakcji ze sklepu (ok. 1000 wierszy). Tabela w bazie zawiera m.in. kolumny:

| Kolumna | Typ (PostgreSQL) | Opis |
|---------|------------------|------|
| Invoice ID | TEXT | Identyfikator faktury |
| Branch | TEXT | Oddział (A, B, C) |
| City | TEXT | Miasto |
| Customer type | TEXT | Typ klienta (Member / Normal) |
| Gender | TEXT | Płeć |
| Product line | TEXT | Linia produktowa |
| Unit price | DOUBLE PRECISION | Cena jednostkowa |
| Quantity | BIGINT | Ilość |
| Tax 5% | DOUBLE PRECISION | Podatek |
| Total | DOUBLE PRECISION | Wartość transakcji |
| Date | TEXT | Data |
| Time | TEXT | Godzina |
| Payment | TEXT | Forma płatności |
| cogs | DOUBLE PRECISION | Koszt własny |
| gross margin percentage | DOUBLE PRECISION | Marża procentowa |
| gross income | DOUBLE PRECISION | Dochód brutto |
| Rating | DOUBLE PRECISION | Ocena klienta |

### Ładowanie danych do PostgreSQL

Dane załadowałem skryptem Python (`main.py`) z wykorzystaniem bibliotek `pandas` i `SQLAlchemy`:

```python
df = pd.read_csv("data/supermarket_sales.csv")
df.to_sql("transactions", engine, if_exists="replace", index=False)
```

Parametry połączenia z bazą:

```
postgresql+psycopg2://postgres:bi@localhost:5432/ntpd
```

Tabela w PostgreSQL nazywa się **`transactions`** (małe litery). W Metabase wyświetla się jako **Transactions**.

### Połączenie Metabase z bazą danych

W Metabase skonfigurowałem nowe źródło danych:

| Parametr | Wartość |
|----------|---------|
| Typ bazy | PostgreSQL |
| Host | `localhost` (lub `host.docker.internal` / nazwa serwisu `postgres` w sieci Docker) |
| Port | `5432` |
| Nazwa bazy | `ntpd` |
| Użytkownik | `postgres` |
| Hasło | `bi` |

Po synchronizacji schematu (`Sync database schema`) Metabase widzi tabelę `transactions` z pełną listą kolumn.

<!-- TODO: zrzut ekranu konfiguracji połączenia z bazą -->
![Metabase - połączenie z PostgreSQL](screen/zad2_load_data.png)
![Metabase - baza danych](screen/zad2_baza.png)


---

## Zadanie 3 - Pytania i wykresy

Utworzyłem trzy pytania (questions) w Metabase - każde inną metodą i z innym typem wizualizacji.

### Pytanie 1 - Kreator wizualny (bez SQL)

**Tytuł:** Średnia ocena klientów według linii produktowej

| Element | Ustawienie |
|---------|------------|
| Źródło | Tabela `Transactions` |
| Podsumuj | Average of `Rating` |
| Grupowanie | `Product line` |
| Sortowanie | Malejąco po średniej ocenie |
| Wizualizacja | **Wykres słupkowy** (poziome słupki) |

**Uzasadnienie wyboru wykresu:** Porównuję kilka kategorii (`Product line`) pod kątem jednej liczby - średniej oceny. Wykres słupkowy pozwala mi szybko zobaczyć, która linia produktowa ma najwyższą i najniższą ocenę, bez czytania wielu liczb z tabeli.

<!-- TODO: zrzut ekranu pytania 1 -->
![Pytanie 1 - średnia ocena per linia produktowa](screen/zad3_1.png)
![Pytanie 1 - średnia ocena per linia produktowa](screen/zad3_2.png)

---

### Pytanie 2 - Agregacja według kategorii

**Tytuł:** Liczba transakcji i suma sprzedaży według miasta

| Element | Ustawienie |
|---------|------------|
| Źródło | Tabela `Transactions` |
| Metryka 1 | **Count** (liczba wierszy / faktur) |
| Metryka 2 | **Sum** of `Total` |
| Grupowanie | `City` |
| Sortowanie | Malejąco po Sum of `Total` |
| Wizualizacja | **Tabela** |

**Uzasadnienie wyboru wykresu:** Mam dwie różne metryki naraz - liczbę zdarzeń i sumę kwot - dla wielu miast. Tabela pokazuje obie wartości dokładnie obok siebie. Wykres słupkowy z dwiema seriami byłby możliwy, ale tabela jest czytelniejsza, gdy porównuję wiele kategorii i dwie miary o różnej skali.

<!-- TODO: zrzut ekranu pytania 2 -->
![Pytanie 2](screen/zad3_2_1.png)
![Pytanie 2](screen/zad3_2_2.png)

---

### Pytanie 3 - Zapytanie SQL

**Tytuł:** Udział form płatności w sprzedaży

```sql
SELECT
  "Payment",
  COUNT(*) AS liczba_platnosci,
  SUM("Total") AS suma_sprzedazy
FROM transactions
GROUP BY "Payment"
ORDER BY suma_sprzedazy DESC;
```

| Element | Ustawienie |
|---------|------------|
| Wizualizacja | **Wykres kołowy** |
| Wartość | `suma_sprzedazy` |
| Kategoria | `Payment` |

**Uzasadnienie wyboru wykresu:** Pokazuję udział kilku kategorii (`Payment`) w całkowitej sprzedaży. Wykres kołowy dobrze oddaje relację „część do całości” - od razu widać, jaka forma płatności dominuje (np. Ewallet, Cash, Credit card).

> **Uwaga techniczna:** W PostgreSQL nazwa tabeli to `transactions` (małe litery). Użycie `"Transactions"` w SQL powoduje błąd `relation "Transactions" does not exist`.

**Alternatywne pytanie SQL (trend w czasie):**

```sql
SELECT
  "Date",
  COUNT(*) AS liczba_faktur,
  SUM("Total") AS suma_sprzedazy
FROM transactions
GROUP BY "Date"
ORDER BY "Date";
```

→ Wizualizacja: **wykres liniowy** - lepszy do pokazania zmian sprzedaży w czasie.

<!-- TODO: zrzut ekranu pytania 3 -->
![Pytanie 3 - udział form płatności](screen/zad3_2_1.png)
![Pytanie 3 - udział form płatności](screen/zad3_2_2.png)


---

## Zadanie 4 - Dashboard

### Cel

Zbudowałem interaktywny dashboard łączący przygotowane pytania z filtrem wspólnym dla wszystkich kart.

### Układ dashboardu

Na dashboardzie umieściłem **cztery karty**:

| Pozycja | Karta | Typ |
|---------|-------|-----|
| Góra, lewo | Łączny przychód (KPI) | Number |
| Góra, prawo | Liczba transakcji (KPI) | Number |
| Środek | Średnia ocena per linia produktowa | Wykres słupkowy |
| Dół | Liczba transakcji i suma sprzedaży per miasto | Tabela |

Na górze dashboardu umieściłem **najważniejsze wskaźniki** (KPI), a niżej wykresy szczegółowe - zgodnie z dobrymi praktykami projektowania dashboardów.

### Filtr dashboardu

Dodałem filtr typu **Text or Category** o nazwie **Miasto**, powiązany ze wszystkimi kartami:

1. W trybie edycji dashboardu kliknąłem **Add a filter**.
2. Wybrałem typ **Category** i nazwałem filtr *Miasto*.
3. Dla każdej karty wskazałem mapowanie na kolumnę **`City`** w danym pytaniu.
4. Zapisałem dashboard.

### Test interaktywności

Po wyborze konkretnego miasta (np. *Yangon*) wszystkie powiązane karty zaktualizowały się automatycznie - KPI, wykres i tabela pokazują dane tylko dla wybranego miasta. Potwierdziłem, że filtr działa poprawnie na wszystkich kartach.

<!-- TODO: zrzut ekranu dashboardu z ustawionym filtrem -->
![Dashboard - filtr Miasto = Yangon](screen/zad4.png)

---

## Zadanie 5 - Wskaźniki, analiza i udostępnianie wyników

### Wskaźniki biznesowe (KPI)

Zdefiniowałem dwa wskaźniki jako osobne pytania typu **Number**:

#### KPI 1 - Łączny przychód

| Element | Wartość |
|---------|---------|
| Metryka | Sum of `Total` |
| Wizualizacja | Number |
| Znaczenie | Główny wskaźnik finansowy - pokazuje łączną wartość sprzedaży |

#### KPI 2 - Liczba transakcji

| Element | Wartość |
|---------|---------|
| Metryka | Count of rows |
| Wizualizacja | Number |
| Znaczenie | Wolumen sprzedaży - ile faktur/transakcji wystąpiło w danych |

Oba KPI umieściłem u góry dashboardu i podpiąłem pod filtr `City`, dzięki czemu wskaźniki reagują na wybór miasta.

<!-- TODO: zrzut ekranu KPI -->
![KPI na dashboardzie](docs/screenshots/zad5_1.png)

---

### Analiza biznesowa

**Pytanie badawcze:** *Które linie produktowe generują największy przychód?*

Do analizy wykorzystałem pytanie z agregacją **Sum(`Total`)** pogrupowaną według **`Product line`**, posortowane malejąco.

**Wnioski:**

Na podstawie wykresu słupkowego i tabeli wyników stwierdziłem, że największy udział w łącznym przychodzie ma linia produktowa **Food and beverages** - generuje ona wyraźnie więcej przychodu niż pozostałe kategorie. Linie takie jak **Sports and travel** czy **Electronic accessories** plasują się niżej. Oznacza to, że asortyment spożywczy jest głównym motorem sprzedaży w analizowanym okresie. Warto rozważyć promocje i rozbudowę oferty w liderujących kategoriach, a jednocześnie analizować marżę (`gross income`) w słabszych liniach - wysoki przychód nie zawsze oznacza wysoką rentowność.

<!-- TODO: zrzut ekranu analizy -->
![Analiza - przychód per linia produktowa](screen/zad5_2.png)

---

### Udostępnianie wyników

Wykorzystałem trzy sposoby udostępniania wyników analizy:

| Sposób | Opis |
|--------|------|
| **Kolekcja** | Wszystkie pytania i dashboard zapisałem w kolekcji *Lab 12 - Supermarket* w Metabase, co umożliwia uporządkowany dostęp w ramach narzędzia BI. |
| **Eksport CSV** | Z pytania agregującego dane per miasto wyeksportowałem wyniki do pliku CSV (przycisk **Download** → CSV) w celu dalszej analizy w Excelu. |
| **Dashboard** | Dashboard udostępniłem w tej samej kolekcji - każdy użytkownik Metabase z dostępem do kolekcji może korzystać z interaktywnego widoku z filtrem `City`. |

---

### Różnice - omówienie teoretyczne

#### Przetwarzanie danych a warstwa Business Intelligence

**Przetwarzanie danych (ETL)** to warstwa techniczna - odpowiada na pytanie *„jak dostarczyć i ułożyć dane?"*. W moim projekcie obejmuje to załadowanie pliku CSV do PostgreSQL skryptem Python (`pandas`, `SQLAlchemy`) oraz utworzenie tabeli `transactions`.

**Warstwa BI (Metabase)** odpowiada na pytanie *„co z tych danych wynika dla biznesu?"*. Metabase nie modyfikuje danych źródłowych - odczytuje je, agreguje, wizualizuje i udostępnia w formie dashboardów, KPI i raportów interaktywnych. ETL przygotowuje „surowiec", BI go interpretuje.

#### Dashboard a raport statyczny

**Dashboard** w Metabase jest **interaktywny** - mogę zmieniać filtry (np. miasto), a wszystkie karty aktualizują się na żywo. Dane pochodzą bezpośrednio z bazy i odświeżają się przy każdym zapytaniu.

**Raport statyczny** (np. eksport PDF lub CSV) to **snapshot** - dokumentuje stan danych w konkretnym momencie. Nie reaguje na filtry ani nie odświeża się automatycznie. W moim projekcie eksport CSV z pytania per miasto to właśnie raport statyczny - jednorazowy wycinek danych.

Dashboard służy do bieżącej analizy i monitorowania; raport statyczny - do dokumentacji lub archiwizacji wyników.

#### Zapytanie ad-hoc a zdefiniowany wskaźnik (KPI)

**Zapytanie ad-hoc** to jednorazowe pytanie zadane „tu i teraz" - np. moje SQL z udziałem form płatności lub szybkie sprawdzenie top 5 miast. Jest elastyczne, ale każda osoba może liczyć metrykę inaczej.

**Zdefiniowany wskaźnik (KPI)** to ustalona, powtarzalna miara - np. *Łączny przychód = SUM(Total)*. KPI na dashboardzie zawsze liczy tę samą formułę, niezależnie od tego, kto go odczytuje. Zapewnia spójność i standard w organizacji.

Ad-hoc odpowiada na jednorazową ciekawość analityka; KPI służy do stałego monitorowania zdrowia biznesu.

---

## Podsumowanie

W ramach laboratorium skonfigurowałem środowisko Docker z PostgreSQL 18.0 i Metabase v0.61.3.3, załadowałem dane sprzedażowe supermarketu do bazy `ntpd`, połączyłem je z Metabase i zbudowałem:

- **3 pytania** (kreator, agregacja, SQL) z różnymi typami wizualizacji,
- **dashboard** z 4 kartami i filtrem `City`,
- **2 KPI** (łączny przychód, liczba transakcji),
- **analizę biznesową** linii produktowych pod kątem przychodu,
- **udostępnienie wyników** przez kolekcję, eksport CSV i dashboard.

Całość pokazuje pełny przepływ danych: od warstwy ETL (Python → PostgreSQL) przez warstwę BI (Metabase) po interaktywną prezentację wyników dla użytkownika biznesowego.

---

## Uruchomienie projektu - skrót

```bash
# 1. Uruchom kontenery
docker compose up -d

# 2. Załaduj dane (odkomentuj ładowanie w main.py)
python main.py

# 3. Otwórz Metabase
# http://localhost:3000
```
