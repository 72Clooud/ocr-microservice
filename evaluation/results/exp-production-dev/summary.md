# Wyniki ewaluacji: exp-production-dev

GPU: NVIDIA A100-SXM4-80GB (2.19 $/h), zbiór: 100 dokumentów, ocenionych: 100, prompt: `c0a4e4f29154`

## Dokumenty

|                                                                           | Wynik   |
|:--------------------------------------------------------------------------|:--------|
| Poprawny JSON za pierwszym razem                                          | 100.0%  |
| Gotowe do zaksięgowania (pola zapisywane przez aplikację bez poprawek)    | 75.0%   |
| Pełny odczyt (wszystkie pola bez poprawek)                                | 70.0%   |
| Poprawne pola krytyczne (numer, NIP sprzedawcy, data wystawienia, brutto) | 94.0%   |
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
| seller.address         | 85.0%      | tak           |         85 |       15 |           0 |          0 |
| seller.vat_id          | 99.0%      | tak           |         99 |        1 |           0 |          0 |
| buyer.name             | 98.9%      | nie           |         94 |        1 |           0 |          5 |
| buyer.address          | 82.1%      | nie           |         78 |       17 |           0 |          0 |
| buyer.vat_id           | 99.0%      | nie           |         99 |        0 |           1 |          0 |
| summary.total_net      | 100.0%     | tak           |        100 |        0 |           0 |          0 |
| summary.total_vat      | 100.0%     | nie           |        100 |        0 |           0 |          0 |
| summary.total_due      | 100.0%     | tak           |        100 |        0 |           0 |          0 |
| summary.currency       | 100.0%     | tak           |        100 |        0 |           0 |          0 |
| line_items.description | 94.7%      | tak           |        197 |       11 |           0 |          0 |
| line_items.quantity    | 100.0%     | tak           |        208 |        0 |           0 |          0 |
| line_items.net_price   | 100.0%     | tak           |        193 |        0 |           0 |         15 |
| line_items.net_value   | 100.0%     | tak           |        193 |        0 |           0 |         15 |
| line_items.vat_rate    | 100.0%     | tak           |        208 |        0 |           0 |          0 |
| (wszystkie pola)       | 97.8%      |               |       2412 |       52 |           1 |         40 |

## Format dokumentu

| Grupa   |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:--------|------------:|:---------------|:--------------------------|:-----------------|
| jpg     |          47 | 98.4%          | 80.9%                     | 100.0%           |
| pdf     |          48 | 97.6%          | 77.1%                     | 97.9%            |
| receipt |           5 | 95.0%          | 0.0%                      | 0.0%             |

## Szablon

| Grupa                            |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:---------------------------------|------------:|:---------------|:--------------------------|:-----------------|
| invoice_template_compact_en.html |          31 | 99.7%          | 96.8%                     | 100.0%           |
| invoice_template_en.html         |          32 | 99.2%          | 87.5%                     | 100.0%           |
| invoice_template_modern_en.html  |          32 | 94.9%          | 53.1%                     | 96.9%            |
| receipt_template.html            |           5 | 95.0%          | 0.0%                      | 0.0%             |

## Zniekształcenie (JPG)

| Grupa                     |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:--------------------------|------------:|:---------------|:--------------------------|:-----------------|
| apply_blur                |          12 | 98.0%          | 66.7%                     | 83.3%            |
| apply_brightness_contrast |          26 | 98.0%          | 69.2%                     | 84.6%            |
| apply_grayscale           |          17 | 97.7%          | 64.7%                     | 82.4%            |
| apply_noise               |          32 | 98.6%          | 78.1%                     | 84.4%            |
| apply_rotation            |          39 | 98.0%          | 71.8%                     | 94.9%            |

## Szybkość i koszt

|                      |   Średnia [s] |   p50 [s] |   p95 [s] |   Maks. [s] |
|:---------------------|--------------:|----------:|----------:|------------:|
| Przygotowanie obrazu |         0.424 |     0.379 |     0.665 |       0.779 |
| Inferencja modelu    |         1.788 |     1.765 |     2.242 |       3.181 |
| Razem                |         2.213 |     2.158 |     2.856 |       3.866 |

Przepustowość: 1627 dokumentów/h, koszt 1000 dokumentów: 1.35 $
