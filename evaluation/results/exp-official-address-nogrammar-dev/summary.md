# Wyniki ewaluacji: exp-official-address-nogrammar-dev

GPU: NVIDIA A100-SXM4-80GB (2.19 $/h), zbiór: 100 dokumentów, ocenionych: 100, prompt: `cb47a6330155`

## Dokumenty

|                                                                           | Wynik   |
|:--------------------------------------------------------------------------|:--------|
| Poprawny JSON za pierwszym razem                                          | 91.0%   |
| Gotowe do zaksięgowania (pola zapisywane przez aplikację bez poprawek)    | 3.0%    |
| Pełny odczyt (wszystkie pola bez poprawek)                                | 1.0%    |
| Poprawne pola krytyczne (numer, NIP sprzedawcy, data wystawienia, brutto) | 86.0%   |
| Zgodna liczba pozycji                                                     | 91.0%   |
| Błędy wywołania modelu                                                    | 0       |

## Pola

| Pole                   | Trafność   | W aplikacji   |   Poprawne |   Błędne |   Pominięte |   Zmyślone |
|:-----------------------|:-----------|:--------------|-----------:|---------:|------------:|-----------:|
| invoice_number         | 86.0%      | tak           |         86 |        5 |           9 |          0 |
| iban                   | 85.7%      | nie           |         60 |        2 |           8 |          0 |
| dates.issue_date       | 91.0%      | tak           |         91 |        0 |           9 |          0 |
| dates.sale_date        | 91.0%      | nie           |         91 |        0 |           9 |          0 |
| dates.due_date         | 90.5%      | nie           |         86 |        0 |           9 |          0 |
| seller.name            | 91.0%      | tak           |         91 |        0 |           9 |          0 |
| seller.address         | 3.0%       | tak           |          3 |       88 |           9 |          0 |
| seller.vat_id          | 91.0%      | tak           |         91 |        0 |           9 |          0 |
| buyer.name             | 90.5%      | nie           |         86 |        0 |           9 |          0 |
| buyer.address          | 1.1%       | nie           |          1 |       85 |           9 |          0 |
| buyer.vat_id           | 91.0%      | nie           |         91 |        0 |           9 |          0 |
| summary.total_net      | 90.0%      | tak           |         90 |        1 |           9 |          0 |
| summary.total_vat      | 91.0%      | nie           |         91 |        0 |           9 |          0 |
| summary.total_due      | 91.0%      | tak           |         91 |        0 |           9 |          0 |
| summary.currency       | 91.0%      | tak           |         91 |        0 |           9 |          0 |
| line_items.description | 88.0%      | tak           |        183 |        2 |          23 |          0 |
| line_items.quantity    | 88.9%      | tak           |        185 |        0 |          23 |          0 |
| line_items.net_price   | 88.1%      | tak           |        170 |        0 |          23 |         15 |
| line_items.net_value   | 88.1%      | tak           |        170 |        0 |          23 |         15 |
| line_items.vat_rate    | 84.1%      | tak           |        175 |        0 |          33 |          0 |
| (wszystkie pola)       | 82.1%      |               |       2023 |      183 |         259 |         30 |

## Format dokumentu

| Grupa   |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:--------|------------:|:---------------|:--------------------------|:-----------------|
| jpg     |          47 | 81.4%          | 4.3%                      | 91.5%            |
| pdf     |          48 | 82.1%          | 2.1%                      | 89.6%            |
| receipt |           5 | 89.0%          | 0.0%                      | 0.0%             |

## Szablon

| Grupa                            |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:---------------------------------|------------:|:---------------|:--------------------------|:-----------------|
| invoice_template_compact_en.html |          31 | 82.2%          | 9.7%                      | 90.3%            |
| invoice_template_en.html         |          32 | 80.9%          | 0.0%                      | 90.6%            |
| invoice_template_modern_en.html  |          32 | 82.2%          | 0.0%                      | 90.6%            |
| receipt_template.html            |           5 | 89.0%          | 0.0%                      | 0.0%             |

## Zniekształcenie (JPG)

| Grupa                     |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:--------------------------|------------:|:---------------|:--------------------------|:-----------------|
| apply_blur                |          12 | 74.5%          | 0.0%                      | 66.7%            |
| apply_brightness_contrast |          26 | 82.6%          | 3.8%                      | 76.9%            |
| apply_grayscale           |          17 | 81.5%          | 0.0%                      | 76.5%            |
| apply_noise               |          32 | 83.3%          | 6.2%                      | 78.1%            |
| apply_rotation            |          39 | 79.5%          | 5.1%                      | 84.6%            |

## Szybkość i koszt

|                      |   Średnia [s] |   p50 [s] |   p95 [s] |   Maks. [s] |
|:---------------------|--------------:|----------:|----------:|------------:|
| Przygotowanie obrazu |         0.325 |     0.295 |     0.518 |       0.56  |
| Inferencja modelu    |         1.899 |     1.881 |     2.264 |       2.385 |
| Razem                |         2.224 |     2.208 |     2.742 |       2.866 |

Przepustowość: 1619 dokumentów/h, koszt 1000 dokumentów: 1.35 $
