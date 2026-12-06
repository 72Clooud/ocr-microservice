# Wyniki ewaluacji: baseline-test

GPU: NVIDIA L4 (0.69 $/h), zbiór: 200 dokumentów, ocenionych: 200, prompt: `c0a4e4f29154`

## Dokumenty

|                                                                           | Wynik   |
|:--------------------------------------------------------------------------|:--------|
| Poprawny JSON za pierwszym razem                                          | 100.0%  |
| Gotowe do zaksięgowania (pola zapisywane przez aplikację bez poprawek)    | 68.0%   |
| Pełny odczyt (wszystkie pola bez poprawek)                                | 60.5%   |
| Poprawne pola krytyczne (numer, NIP sprzedawcy, data wystawienia, brutto) | 97.0%   |
| Zgodna liczba pozycji                                                     | 100.0%  |
| Błędy wywołania modelu                                                    | 0       |

## Pola

| Pole                   | Trafność   | W aplikacji   |   Poprawne |   Błędne |   Pominięte |   Zmyślone |
|:-----------------------|:-----------|:--------------|-----------:|---------:|------------:|-----------:|
| invoice_number         | 97.0%      | tak           |        194 |        6 |           0 |          0 |
| iban                   | 94.4%      | nie           |        136 |        8 |           0 |          0 |
| dates.issue_date       | 99.5%      | tak           |        199 |        1 |           0 |          0 |
| dates.sale_date        | 99.5%      | nie           |        199 |        1 |           0 |          0 |
| dates.due_date         | 100.0%     | nie           |        191 |        0 |           0 |          9 |
| seller.name            | 98.5%      | tak           |        197 |        3 |           0 |          0 |
| seller.address         | 82.5%      | tak           |        165 |       35 |           0 |          0 |
| seller.vat_id          | 100.0%     | tak           |        200 |        0 |           0 |          0 |
| buyer.name             | 97.9%      | nie           |        187 |        4 |           0 |          8 |
| buyer.address          | 79.1%      | nie           |        151 |       40 |           0 |          0 |
| buyer.vat_id           | 99.0%      | nie           |        198 |        0 |           2 |          0 |
| summary.total_net      | 100.0%     | tak           |        200 |        0 |           0 |          0 |
| summary.total_vat      | 100.0%     | nie           |        200 |        0 |           0 |          0 |
| summary.total_due      | 100.0%     | tak           |        200 |        0 |           0 |          0 |
| summary.currency       | 100.0%     | tak           |        200 |        0 |           0 |          0 |
| line_items.description | 92.5%      | tak           |        360 |       29 |           0 |          0 |
| line_items.quantity    | 97.2%      | tak           |        378 |        0 |          11 |          0 |
| line_items.net_price   | 100.0%     | tak           |        363 |        0 |           0 |         26 |
| line_items.net_value   | 100.0%     | tak           |        363 |        0 |           0 |         26 |
| line_items.vat_rate    | 100.0%     | tak           |        389 |        0 |           0 |          0 |
| (wszystkie pola)       | 97.1%      |               |       4670 |      127 |          13 |         69 |

## Format dokumentu

| Grupa   |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:--------|------------:|:---------------|:--------------------------|:-----------------|
| jpg     |          95 | 96.3%          | 61.1%                     | 100.0%           |
| pdf     |          96 | 98.0%          | 81.2%                     | 100.0%           |
| receipt |           9 | 95.5%          | 0.0%                      | 33.3%            |

## Szablon

| Grupa                            |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:---------------------------------|------------:|:---------------|:--------------------------|:-----------------|
| invoice_template_compact_en.html |          63 | 98.0%          | 82.5%                     | 100.0%           |
| invoice_template_en.html         |          64 | 99.2%          | 90.6%                     | 100.0%           |
| invoice_template_modern_en.html  |          64 | 94.0%          | 40.6%                     | 100.0%           |
| receipt_template.html            |           9 | 95.5%          | 0.0%                      | 33.3%            |

## Zniekształcenie (JPG)

| Grupa                     |   Dokumenty | Trafność pól   | Gotowe do zaksięgowania   | Pola krytyczne   |
|:--------------------------|------------:|:---------------|:--------------------------|:-----------------|
| apply_blur                |          17 | 97.6%          | 58.8%                     | 100.0%           |
| apply_brightness_contrast |          45 | 96.0%          | 55.6%                     | 95.6%            |
| apply_grayscale           |          36 | 96.9%          | 66.7%                     | 97.2%            |
| apply_noise               |          59 | 96.2%          | 55.9%                     | 93.2%            |
| apply_rotation            |          77 | 96.2%          | 51.9%                     | 93.5%            |
| none                      |           3 | 92.2%          | 33.3%                     | 100.0%           |

## Szybkość i koszt

|                      |   Średnia [s] |   p50 [s] |   p95 [s] |   Maks. [s] |
|:---------------------|--------------:|----------:|----------:|------------:|
| Przygotowanie obrazu |         0.861 |     0.342 |     0.595 |     104.674 |
| Inferencja modelu    |         2.831 |     2.799 |     3.436 |       6.561 |
| Razem                |         3.692 |     3.157 |     3.977 |     108.171 |

Przepustowość: 975 dokumentów/h, koszt 1000 dokumentów: 0.71 $
