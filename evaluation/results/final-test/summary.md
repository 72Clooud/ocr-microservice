# Wyniki ewaluacji: final-test

GPU: NVIDIA L4 (0.69 $/h), zbiór: 200 dokumentów, ocenionych: 200, prompt: `c0a4e4f29154`, llama.cpp: b13235-6790357d4, błędy wywołania modelu: 0

## Dokumenty odczytane bez błędu

|                               | Faktury (191)   | Wszystkie dokumenty (200)   |
|:------------------------------|:----------------|:----------------------------|
| Poprawny JSON                 | 100.0%          | 100.0%                      |
| Zgodna liczba pozycji         | 100.0%          | 100.0%                      |
| Dane księgowe                 | 97.4%           | 93.0%                       |
| Dane księgowe i opisy pozycji | 88.5%           | 84.5%                       |
| Dane księgowe i dane dostawcy | 71.7%           | 68.5%                       |
| Wszystkie pola                | 62.8%           | 60.0%                       |

## Pola (faktury)

| Pole                   | Trafność   | W aplikacji   |   Poprawne |   Błędne |   Pominięte |   Zmyślone |
|:-----------------------|:-----------|:--------------|-----------:|---------:|------------:|-----------:|
| invoice_number         | 100.0%     | tak           |        191 |        0 |           0 |          0 |
| iban                   | 94.4%      | tak           |        136 |        8 |           0 |          0 |
| dates.issue_date       | 100.0%     | tak           |        191 |        0 |           0 |          0 |
| dates.sale_date        | 100.0%     | nie           |        191 |        0 |           0 |          0 |
| dates.due_date         | 100.0%     | nie           |        191 |        0 |           0 |          0 |
| seller.name            | 98.4%      | tak           |        188 |        3 |           0 |          0 |
| seller.address         | 80.1%      | tak           |        153 |       38 |           0 |          0 |
| seller.vat_id          | 100.0%     | tak           |        191 |        0 |           0 |          0 |
| buyer.name             | 97.9%      | nie           |        187 |        4 |           0 |          0 |
| buyer.address          | 78.0%      | nie           |        149 |       42 |           0 |          0 |
| buyer.vat_id           | 99.5%      | nie           |        190 |        0 |           1 |          0 |
| summary.total_net      | 100.0%     | tak           |        191 |        0 |           0 |          0 |
| summary.total_vat      | 100.0%     | nie           |        191 |        0 |           0 |          0 |
| summary.total_due      | 100.0%     | tak           |        191 |        0 |           0 |          0 |
| summary.currency       | 100.0%     | tak           |        191 |        0 |           0 |          0 |
| line_items.description | 92.0%      | tak           |        334 |       29 |           0 |          0 |
| line_items.quantity    | 95.9%      | tak           |        348 |        0 |          15 |          0 |
| line_items.net_price   | 100.0%     | tak           |        363 |        0 |           0 |          0 |
| line_items.net_value   | 100.0%     | tak           |        363 |        0 |           0 |          0 |
| line_items.vat_rate    | 100.0%     | tak           |        363 |        0 |           0 |          0 |
| (wszystkie pola)       | 97.0%      |               |       4493 |      124 |          16 |          0 |

## Format dokumentu

| Grupa   |   Dokumenty | Trafność pól   | Dane księgowe   | Księgowe i opisy   | Księgowe i dostawcy   |
|:--------|------------:|:---------------|:----------------|:-------------------|:----------------------|
| jpg     |          95 | 96.2%          | 97.9%           | 87.4%              | 62.1%                 |
| pdf     |          96 | 97.7%          | 96.9%           | 89.6%              | 81.2%                 |
| receipt |           9 | 95.5%          | 0.0%            | 0.0%               | 0.0%                  |

## Szablon

| Grupa                            |   Dokumenty | Trafność pól   | Dane księgowe   | Księgowe i opisy   | Księgowe i dostawcy   |
|:---------------------------------|------------:|:---------------|:----------------|:-------------------|:----------------------|
| invoice_template_compact_en.html |          63 | 97.7%          | 92.1%           | 85.7%              | 87.3%                 |
| invoice_template_en.html         |          64 | 99.2%          | 100.0%          | 92.2%              | 89.1%                 |
| invoice_template_modern_en.html  |          64 | 93.8%          | 100.0%          | 87.5%              | 39.1%                 |
| receipt_template.html            |           9 | 95.5%          | 0.0%            | 0.0%               | 0.0%                  |

## Zniekształcenie (faktury JPG)

| Grupa                     |   Dokumenty | Trafność pól   | Dane księgowe   | Księgowe i opisy   | Księgowe i dostawcy   |
|:--------------------------|------------:|:---------------|:----------------|:-------------------|:----------------------|
| apply_blur                |          16 | 97.3%          | 100.0%          | 75.0%              | 81.2%                 |
| apply_brightness_contrast |          42 | 95.9%          | 97.6%           | 85.7%              | 57.1%                 |
| apply_grayscale           |          35 | 96.8%          | 97.1%           | 94.3%              | 65.7%                 |
| apply_noise               |          53 | 96.4%          | 98.1%           | 86.8%              | 62.3%                 |
| apply_rotation            |          69 | 96.2%          | 100.0%          | 89.9%              | 60.9%                 |
| none                      |           3 | 92.2%          | 66.7%           | 66.7%              | 33.3%                 |

## Liczba zniekształceń (faktury JPG)

|   Grupa |   Dokumenty | Trafność pól   | Dane księgowe   | Księgowe i opisy   | Księgowe i dostawcy   |
|--------:|------------:|:---------------|:----------------|:-------------------|:----------------------|
|       0 |           3 | 92.2%          | 66.7%           | 66.7%              | 33.3%                 |
|       1 |          16 | 97.1%          | 100.0%          | 93.8%              | 68.8%                 |
|       2 |          41 | 96.3%          | 100.0%          | 87.8%              | 61.0%                 |
|       3 |          23 | 95.3%          | 95.7%           | 78.3%              | 60.9%                 |
|       4 |          12 | 97.7%          | 100.0%          | 100.0%             | 66.7%                 |

## Szybkość i koszt

|                      |   Średnia [s] |   p50 [s] |   p95 [s] |   Maks. [s] |
|:---------------------|--------------:|----------:|----------:|------------:|
| Przygotowanie obrazu |         1.403 |     0.428 |     0.853 |     195.29  |
| Inferencja modelu    |         2.639 |     2.66  |     3.168 |       4.366 |
| Razem                |         4.042 |     3.071 |     3.808 |     198.754 |

Przy medianie czasu: przepustowość 1172 dokumentów/h, koszt 1000 dokumentów: 0.59 $
