# Wyniki ewaluacji: baseline-dev

GPU: NVIDIA L4 (0.69 $/h), zbiór: 100 dokumentów, ocenionych: 100, prompt: `c0a4e4f29154`

## Dokumenty

|                                                                           | Wynik   |
|:--------------------------------------------------------------------------|:--------|
| Poprawny JSON za pierwszym razem                                          | 100.0%  |
| Gotowe do zaksięgowania (pola zapisywane przez aplikację bez poprawek)    | 76.0%   |
| Pełny odczyt (wszystkie pola bez poprawek)                                | 72.0%   |
| Poprawne pola krytyczne (numer, NIP sprzedawcy, data wystawienia, brutto) | 95.0%   |
| Zgodna liczba pozycji                                                     | 100.0%  |
| Błędy wywołania modelu                                                    | 0       |

## Pola

| Pole                   | Trafność   | W aplikacji   |   Poprawne |   Błędne |   Pominięte |   Zmyślone |
|:-----------------------|:-----------|:--------------|-----------:|---------:|------------:|-----------:|
| invoice_number         | 95.0%      | tak           |         95 |        5 |           0 |          0 |
| iban                   | 97.1%      | nie           |         68 |        2 |           0 |          0 |
| dates.issue_date       | 100.0%     | tak           |        100 |        0 |           0 |          0 |
| dates.sale_date        | 100.0%     | nie           |        100 |        0 |           0 |          0 |
| dates.due_date         | 100.0%     | nie           |         95 |        0 |           0 |          5 |
| seller.name            | 100.0%     | tak           |        100 |        0 |           0 |          0 |
| seller.address         | 86.0%      | tak           |         86 |       14 |           0 |          0 |
| seller.vat_id          | 100.0%     | tak           |        100 |        0 |           0 |          0 |
| buyer.name             | 100.0%     | nie           |         95 |        0 |           0 |          5 |
| buyer.address          | 83.2%      | nie           |         79 |       16 |           0 |          0 |
| buyer.vat_id           | 100.0%     | nie           |        100 |        0 |           0 |          0 |
| summary.total_net      | 100.0%     | tak           |        100 |        0 |           0 |          0 |
| summary.total_vat      | 100.0%     | nie           |        100 |        0 |           0 |          0 |
| summary.total_due      | 100.0%     | tak           |        100 |        0 |           0 |          0 |
| summary.currency       | 100.0%     | tak           |        100 |        0 |           0 |          0 |
| line_items.description | 94.7%      | tak           |        197 |       11 |           0 |          0 |
| line_items.quantity    | 100.0%     | tak           |        208 |        0 |           0 |          0 |
| line_items.net_price   | 100.0%     | tak           |        193 |        0 |           0 |         15 |
| line_items.net_value   | 100.0%     | tak           |        193 |        0 |           0 |         15 |
| line_items.vat_rate    | 100.0%     | tak           |        208 |        0 |           0 |          0 |
| (wszystkie pola)       | 98.1%      |               |       2417 |       48 |           0 |         40 |

## Format dokumentu

| Grupa   |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:--------|------------:|:---------------|:--------------------------|:-----------------|
| jpg     |          47 | 98.5%          | 80.9%                     | 100.0%           |
| pdf     |          48 | 97.9%          | 79.2%                     | 100.0%           |
| receipt |           5 | 95.0%          | 0.0%                      | 0.0%             |

## Szablon

| Grupa                            |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:---------------------------------|------------:|:---------------|:--------------------------|:-----------------|
| invoice_template_compact_en.html |          31 | 99.9%          | 96.8%                     | 100.0%           |
| invoice_template_en.html         |          32 | 99.2%          | 87.5%                     | 100.0%           |
| invoice_template_modern_en.html  |          32 | 95.4%          | 56.2%                     | 100.0%           |
| receipt_template.html            |           5 | 95.0%          | 0.0%                      | 0.0%             |

## Zniekształcenie (JPG)

| Grupa                     |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:--------------------------|------------:|:---------------|:--------------------------|:-----------------|
| apply_blur                |          12 | 98.0%          | 66.7%                     | 83.3%            |
| apply_brightness_contrast |          26 | 98.1%          | 69.2%                     | 84.6%            |
| apply_grayscale           |          17 | 97.7%          | 64.7%                     | 82.4%            |
| apply_noise               |          32 | 98.7%          | 78.1%                     | 84.4%            |
| apply_rotation            |          39 | 98.1%          | 71.8%                     | 94.9%            |

## Szybkość i koszt

|                      |   Średnia [s] |   p50 [s] |   p95 [s] |   Maks. [s] |
|:---------------------|--------------:|----------:|----------:|------------:|
| Przygotowanie obrazu |         0.361 |     0.359 |     0.64  |       0.882 |
| Inferencja modelu    |         2.895 |     2.928 |     3.45  |       3.968 |
| Razem                |         3.256 |     3.284 |     3.983 |       4.343 |

Przepustowość: 1106 dokumentów/h, koszt 1000 dokumentów: 0.62 $
