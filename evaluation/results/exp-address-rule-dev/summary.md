# Wyniki ewaluacji: exp-address-rule-dev

GPU: NVIDIA A100-SXM4-80GB (2.19 $/h), zbiór: 100 dokumentów, ocenionych: 100, prompt: `f97ff96cccfc`

## Dokumenty

|                                                                           | Wynik   |
|:--------------------------------------------------------------------------|:--------|
| Poprawny JSON za pierwszym razem                                          | 100.0%  |
| Gotowe do zaksięgowania (pola zapisywane przez aplikację bez poprawek)    | 78.0%   |
| Pełny odczyt (wszystkie pola bez poprawek)                                | 75.0%   |
| Poprawne pola krytyczne (numer, NIP sprzedawcy, data wystawienia, brutto) | 94.0%   |
| Zgodna liczba pozycji                                                     | 99.0%   |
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
| seller.address         | 91.0%      | tak           |         91 |        9 |           0 |          0 |
| seller.vat_id          | 99.0%      | tak           |         99 |        1 |           0 |          0 |
| buyer.name             | 100.0%     | nie           |         95 |        0 |           0 |          5 |
| buyer.address          | 89.5%      | nie           |         85 |       10 |           0 |          0 |
| buyer.vat_id           | 99.0%      | nie           |         99 |        0 |           1 |          0 |
| summary.total_net      | 99.0%      | tak           |         99 |        1 |           0 |          0 |
| summary.total_vat      | 100.0%     | nie           |        100 |        0 |           0 |          0 |
| summary.total_due      | 100.0%     | tak           |        100 |        0 |           0 |          0 |
| summary.currency       | 100.0%     | tak           |        100 |        0 |           0 |          0 |
| line_items.description | 93.8%      | tak           |        195 |       12 |           1 |          0 |
| line_items.quantity    | 97.1%      | tak           |        202 |        1 |           5 |          0 |
| line_items.net_price   | 96.9%      | tak           |        187 |        1 |           5 |         15 |
| line_items.net_value   | 96.9%      | tak           |        187 |        1 |           5 |         15 |
| line_items.vat_rate    | 97.6%      | tak           |        203 |        0 |           5 |          0 |
| (wszystkie pola)       | 97.4%      |               |       2400 |       43 |          22 |         40 |

## Format dokumentu

| Grupa   |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:--------|------------:|:---------------|:--------------------------|:-----------------|
| jpg     |          47 | 96.7%          | 85.1%                     | 100.0%           |
| pdf     |          48 | 98.3%          | 79.2%                     | 97.9%            |
| receipt |           5 | 94.0%          | 0.0%                      | 0.0%             |

## Szablon

| Grupa                            |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:---------------------------------|------------:|:---------------|:--------------------------|:-----------------|
| invoice_template_compact_en.html |          31 | 99.9%          | 96.8%                     | 100.0%           |
| invoice_template_en.html         |          32 | 96.1%          | 87.5%                     | 100.0%           |
| invoice_template_modern_en.html  |          32 | 96.6%          | 62.5%                     | 96.9%            |
| receipt_template.html            |           5 | 94.0%          | 0.0%                      | 0.0%             |

## Zniekształcenie (JPG)

| Grupa                     |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:--------------------------|------------:|:---------------|:--------------------------|:-----------------|
| apply_blur                |          12 | 95.4%          | 66.7%                     | 83.3%            |
| apply_brightness_contrast |          26 | 94.0%          | 69.2%                     | 84.6%            |
| apply_grayscale           |          17 | 98.0%          | 70.6%                     | 82.4%            |
| apply_noise               |          32 | 98.8%          | 81.2%                     | 84.4%            |
| apply_rotation            |          39 | 95.9%          | 76.9%                     | 94.9%            |

## Szybkość i koszt

|                      |   Średnia [s] |   p50 [s] |   p95 [s] |   Maks. [s] |
|:---------------------|--------------:|----------:|----------:|------------:|
| Przygotowanie obrazu |         0.423 |     0.379 |     0.719 |       0.803 |
| Inferencja modelu    |         1.691 |     1.707 |     2.068 |       2.254 |
| Razem                |         2.115 |     2.103 |     2.668 |       2.933 |

Przepustowość: 1702 dokumentów/h, koszt 1000 dokumentów: 1.29 $
