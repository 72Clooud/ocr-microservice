# Wyniki ewaluacji: prompt-rules-dev

GPU: NVIDIA L4 (0.69 $/h), zbiór: 100 dokumentów, ocenionych: 100, prompt: `600269ffedf2`

## Dokumenty

|                                                                           | Wynik   |
|:--------------------------------------------------------------------------|:--------|
| Poprawny JSON za pierwszym razem                                          | 100.0%  |
| Gotowe do zaksięgowania (pola zapisywane przez aplikację bez poprawek)    | 83.0%   |
| Pełny odczyt (wszystkie pola bez poprawek)                                | 69.0%   |
| Poprawne pola krytyczne (numer, NIP sprzedawcy, data wystawienia, brutto) | 95.0%   |
| Zgodna liczba pozycji                                                     | 100.0%  |
| Błędy wywołania modelu                                                    | 0       |

## Pola

| Pole                   | Trafność   | W aplikacji   |   Poprawne |   Błędne |   Pominięte |   Zmyślone |
|:-----------------------|:-----------|:--------------|-----------:|---------:|------------:|-----------:|
| invoice_number         | 95.0%      | tak           |         95 |        5 |           0 |          0 |
| iban                   | 78.6%      | nie           |         55 |        5 |          10 |          0 |
| dates.issue_date       | 98.0%      | tak           |         98 |        0 |           2 |          0 |
| dates.sale_date        | 100.0%     | nie           |        100 |        0 |           0 |          0 |
| dates.due_date         | 100.0%     | nie           |         95 |        0 |           0 |          3 |
| seller.name            | 99.0%      | tak           |         99 |        1 |           0 |          0 |
| seller.address         | 98.0%      | tak           |         98 |        2 |           0 |          0 |
| seller.vat_id          | 100.0%     | tak           |        100 |        0 |           0 |          0 |
| buyer.name             | 100.0%     | nie           |         95 |        0 |           0 |          2 |
| buyer.address          | 97.9%      | nie           |         93 |        2 |           0 |          0 |
| buyer.vat_id           | 100.0%     | nie           |        100 |        0 |           0 |          0 |
| summary.total_net      | 98.0%      | tak           |         98 |        2 |           0 |          0 |
| summary.total_vat      | 100.0%     | nie           |        100 |        0 |           0 |          0 |
| summary.total_due      | 100.0%     | tak           |        100 |        0 |           0 |          0 |
| summary.currency       | 99.0%      | tak           |         99 |        0 |           1 |          0 |
| line_items.description | 95.2%      | tak           |        198 |       10 |           0 |          0 |
| line_items.quantity    | 100.0%     | tak           |        208 |        0 |           0 |          0 |
| line_items.net_price   | 100.0%     | tak           |        193 |        0 |           0 |         15 |
| line_items.net_value   | 100.0%     | tak           |        193 |        0 |           0 |         15 |
| line_items.vat_rate    | 100.0%     | tak           |        208 |        0 |           0 |          0 |
| (wszystkie pola)       | 98.4%      |               |       2425 |       27 |          13 |         35 |

## Format dokumentu

| Grupa   |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:--------|------------:|:---------------|:--------------------------|:-----------------|
| jpg     |          47 | 98.9%          | 87.2%                     | 100.0%           |
| pdf     |          48 | 98.5%          | 87.5%                     | 100.0%           |
| receipt |           5 | 91.0%          | 0.0%                      | 0.0%             |

## Szablon

| Grupa                            |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:---------------------------------|------------:|:---------------|:--------------------------|:-----------------|
| invoice_template_compact_en.html |          31 | 99.7%          | 96.8%                     | 100.0%           |
| invoice_template_en.html         |          32 | 98.8%          | 84.4%                     | 100.0%           |
| invoice_template_modern_en.html  |          32 | 97.6%          | 81.2%                     | 100.0%           |
| receipt_template.html            |           5 | 91.0%          | 0.0%                      | 0.0%             |

## Zniekształcenie (JPG)

| Grupa                     |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:--------------------------|------------:|:---------------|:--------------------------|:-----------------|
| apply_blur                |          12 | 97.4%          | 66.7%                     | 83.3%            |
| apply_brightness_contrast |          26 | 98.0%          | 73.1%                     | 84.6%            |
| apply_grayscale           |          17 | 97.7%          | 76.5%                     | 82.4%            |
| apply_noise               |          32 | 98.3%          | 78.1%                     | 84.4%            |
| apply_rotation            |          39 | 98.4%          | 79.5%                     | 94.9%            |

## Szybkość i koszt

|                      |   Średnia [s] |   p50 [s] |   p95 [s] |   Maks. [s] |
|:---------------------|--------------:|----------:|----------:|------------:|
| Przygotowanie obrazu |         0.318 |     0.368 |     0.632 |       0.84  |
| Inferencja modelu    |         2.83  |     2.881 |     3.429 |       3.592 |
| Razem                |         3.148 |     3.134 |     3.908 |       4.222 |

Przepustowość: 1143 dokumentów/h, koszt 1000 dokumentów: 0.60 $
