# Wyniki ewaluacji: exp-official-dev

GPU: NVIDIA A100-SXM4-80GB (2.19 $/h), zbiór: 100 dokumentów, ocenionych: 100, prompt: `367766eb04ba`

## Dokumenty

|                                                                           | Wynik   |
|:--------------------------------------------------------------------------|:--------|
| Poprawny JSON za pierwszym razem                                          | 99.0%   |
| Gotowe do zaksięgowania (pola zapisywane przez aplikację bez poprawek)    | 76.0%   |
| Pełny odczyt (wszystkie pola bez poprawek)                                | 70.0%   |
| Poprawne pola krytyczne (numer, NIP sprzedawcy, data wystawienia, brutto) | 94.0%   |
| Zgodna liczba pozycji                                                     | 97.0%   |
| Błędy wywołania modelu                                                    | 0       |

## Pola

| Pole                   | Trafność   | W aplikacji   |   Poprawne |   Błędne |   Pominięte |   Zmyślone |
|:-----------------------|:-----------|:--------------|-----------:|---------:|------------:|-----------:|
| invoice_number         | 94.0%      | tak           |         94 |        5 |           1 |          0 |
| iban                   | 95.7%      | nie           |         67 |        2 |           1 |          0 |
| dates.issue_date       | 99.0%      | tak           |         99 |        0 |           1 |          0 |
| dates.sale_date        | 99.0%      | nie           |         99 |        0 |           1 |          0 |
| dates.due_date         | 98.9%      | nie           |         94 |        0 |           1 |          0 |
| seller.name            | 99.0%      | tak           |         99 |        0 |           1 |          0 |
| seller.address         | 88.0%      | tak           |         88 |       11 |           1 |          0 |
| seller.vat_id          | 99.0%      | tak           |         99 |        0 |           1 |          0 |
| buyer.name             | 98.9%      | nie           |         94 |        0 |           1 |          0 |
| buyer.address          | 83.2%      | nie           |         79 |       15 |           1 |          0 |
| buyer.vat_id           | 99.0%      | nie           |         99 |        0 |           1 |          0 |
| summary.total_net      | 98.0%      | tak           |         98 |        1 |           1 |          0 |
| summary.total_vat      | 99.0%      | nie           |         99 |        0 |           1 |          0 |
| summary.total_due      | 99.0%      | tak           |         99 |        0 |           1 |          0 |
| summary.currency       | 99.0%      | tak           |         99 |        0 |           1 |          0 |
| line_items.description | 92.8%      | tak           |        193 |       11 |           4 |          1 |
| line_items.quantity    | 94.7%      | tak           |        197 |        2 |           9 |          1 |
| line_items.net_price   | 93.8%      | tak           |        181 |        3 |           9 |         16 |
| line_items.net_value   | 93.8%      | tak           |        181 |        3 |           9 |         16 |
| line_items.vat_rate    | 93.3%      | tak           |        194 |        0 |          14 |          1 |
| (wszystkie pola)       | 95.4%      |               |       2352 |       53 |          60 |         35 |

## Format dokumentu

| Grupa   |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:--------|------------:|:---------------|:--------------------------|:-----------------|
| jpg     |          47 | 96.2%          | 80.9%                     | 100.0%           |
| pdf     |          48 | 94.8%          | 79.2%                     | 97.9%            |
| receipt |           5 | 94.0%          | 0.0%                      | 0.0%             |

## Szablon

| Grupa                            |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:---------------------------------|------------:|:---------------|:--------------------------|:-----------------|
| invoice_template_compact_en.html |          31 | 99.9%          | 96.8%                     | 100.0%           |
| invoice_template_en.html         |          32 | 95.5%          | 81.2%                     | 100.0%           |
| invoice_template_modern_en.html  |          32 | 91.1%          | 62.5%                     | 96.9%            |
| receipt_template.html            |           5 | 94.0%          | 0.0%                      | 0.0%             |

## Zniekształcenie (JPG)

| Grupa                     |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:--------------------------|------------:|:---------------|:--------------------------|:-----------------|
| apply_blur                |          12 | 95.1%          | 66.7%                     | 83.3%            |
| apply_brightness_contrast |          26 | 94.0%          | 69.2%                     | 84.6%            |
| apply_grayscale           |          17 | 97.0%          | 58.8%                     | 82.4%            |
| apply_noise               |          32 | 98.5%          | 78.1%                     | 84.4%            |
| apply_rotation            |          39 | 95.2%          | 71.8%                     | 94.9%            |

## Szybkość i koszt

|                      |   Średnia [s] |   p50 [s] |   p95 [s] |   Maks. [s] |
|:---------------------|--------------:|----------:|----------:|------------:|
| Przygotowanie obrazu |         0.276 |     0.267 |     0.441 |       0.482 |
| Inferencja modelu    |         1.75  |     1.727 |     2.169 |       2.377 |
| Razem                |         2.026 |     1.997 |     2.564 |       2.793 |

Przepustowość: 1777 dokumentów/h, koszt 1000 dokumentów: 1.23 $
