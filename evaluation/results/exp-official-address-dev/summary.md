# Wyniki ewaluacji: exp-official-address-dev

GPU: NVIDIA A100-SXM4-80GB (2.19 $/h), zbiór: 100 dokumentów, ocenionych: 100, prompt: `cb47a6330155`

## Dokumenty

|                                                                           | Wynik   |
|:--------------------------------------------------------------------------|:--------|
| Poprawny JSON za pierwszym razem                                          | 100.0%  |
| Gotowe do zaksięgowania (pola zapisywane przez aplikację bez poprawek)    | 3.0%    |
| Pełny odczyt (wszystkie pola bez poprawek)                                | 1.0%    |
| Poprawne pola krytyczne (numer, NIP sprzedawcy, data wystawienia, brutto) | 93.0%   |
| Zgodna liczba pozycji                                                     | 98.0%   |
| Błędy wywołania modelu                                                    | 0       |

## Pola

| Pole                   | Trafność   | W aplikacji   |   Poprawne |   Błędne |   Pominięte |   Zmyślone |
|:-----------------------|:-----------|:--------------|-----------:|---------:|------------:|-----------:|
| invoice_number         | 95.0%      | tak           |         95 |        5 |           0 |          0 |
| iban                   | 97.1%      | nie           |         68 |        2 |           0 |          0 |
| dates.issue_date       | 100.0%     | tak           |        100 |        0 |           0 |          0 |
| dates.sale_date        | 100.0%     | nie           |        100 |        0 |           0 |          0 |
| dates.due_date         | 100.0%     | nie           |         95 |        0 |           0 |          0 |
| seller.name            | 100.0%     | tak           |        100 |        0 |           0 |          0 |
| seller.address         | 3.0%       | tak           |          3 |       97 |           0 |          0 |
| seller.vat_id          | 98.0%      | tak           |         98 |        0 |           2 |          0 |
| buyer.name             | 97.9%      | nie           |         93 |        0 |           2 |          0 |
| buyer.address          | 1.1%       | nie           |          1 |       92 |           2 |          0 |
| buyer.vat_id           | 98.0%      | nie           |         98 |        0 |           2 |          0 |
| summary.total_net      | 97.0%      | tak           |         97 |        1 |           2 |          0 |
| summary.total_vat      | 98.0%      | nie           |         98 |        0 |           2 |          0 |
| summary.total_due      | 98.0%      | tak           |         98 |        0 |           2 |          0 |
| summary.currency       | 98.0%      | tak           |         98 |        0 |           2 |          0 |
| line_items.description | 92.8%      | tak           |        193 |       11 |           4 |          0 |
| line_items.quantity    | 98.1%      | tak           |        204 |        0 |           4 |          0 |
| line_items.net_price   | 97.9%      | tak           |        189 |        0 |           4 |         15 |
| line_items.net_value   | 97.9%      | tak           |        189 |        0 |           4 |         15 |
| line_items.vat_rate    | 92.3%      | tak           |        192 |        0 |          16 |          0 |
| (wszystkie pola)       | 89.6%      |               |       2209 |      208 |          48 |         30 |

## Format dokumentu

| Grupa   |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:--------|------------:|:---------------|:--------------------------|:-----------------|
| jpg     |          47 | 89.0%          | 4.3%                      | 97.9%            |
| pdf     |          48 | 90.3%          | 2.1%                      | 97.9%            |
| receipt |           5 | 89.0%          | 0.0%                      | 0.0%             |

## Szablon

| Grupa                            |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:---------------------------------|------------:|:---------------|:--------------------------|:-----------------|
| invoice_template_compact_en.html |          31 | 87.8%          | 9.7%                      | 93.5%            |
| invoice_template_en.html         |          32 | 90.0%          | 0.0%                      | 100.0%           |
| invoice_template_modern_en.html  |          32 | 91.1%          | 0.0%                      | 100.0%           |
| receipt_template.html            |           5 | 89.0%          | 0.0%                      | 0.0%             |

## Zniekształcenie (JPG)

| Grupa                     |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:--------------------------|------------:|:---------------|:--------------------------|:-----------------|
| apply_blur                |          12 | 82.7%          | 0.0%                      | 75.0%            |
| apply_brightness_contrast |          26 | 90.6%          | 3.8%                      | 84.6%            |
| apply_grayscale           |          17 | 89.6%          | 0.0%                      | 82.4%            |
| apply_noise               |          32 | 88.1%          | 6.2%                      | 81.2%            |
| apply_rotation            |          39 | 88.7%          | 5.1%                      | 92.3%            |

## Szybkość i koszt

|                      |   Średnia [s] |   p50 [s] |   p95 [s] |   Maks. [s] |
|:---------------------|--------------:|----------:|----------:|------------:|
| Przygotowanie obrazu |         0.401 |     0.352 |     0.666 |       0.814 |
| Inferencja modelu    |         1.897 |     1.86  |     2.271 |       2.428 |
| Razem                |         2.298 |     2.27  |     2.969 |       3.073 |

Przepustowość: 1566 dokumentów/h, koszt 1000 dokumentów: 1.40 $
