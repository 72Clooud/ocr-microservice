# Eksperymenty z konfiguracją modelu GLM-OCR

Cel: sprawdzić, czy zmiany w sposobie odpytywania modelu poprawiają jakość odczytu faktur, bez zmiany
danych wysyłanych do backendu Java (`InvoiceData` w webhooku). Warianty są zdefiniowane w `variants.py`;
wariant `production` uruchamia niezmieniony kod z `src/tasks.py`.

Wszystkie eksperymenty wykonano na **zbiorze roboczym** (100 dokumentów, ziarno 7). Zbiór testowy
(200 dokumentów, ziarno 42) służy wyłącznie do końcowego pomiaru, żeby nie dopasować konfiguracji do danych
testowych. Teksty promptów są zapisane w `results/<przebieg>/prompt.txt`.

## Wyniki (zbiór roboczy)

| Przebieg | Wariant | GPU | Poprawny JSON | Gotowe do zaksięgowania | Pełny odczyt | Pola krytyczne | Trafność pól | Czas p50 |
|---|---|---|---|---|---|---|---|---|
| baseline-dev | production | L4 | 100% | 76% | 72% | 95% | 98,1% | 3,28 s |
| prompt-rules-dev | prompt z 5 regułami | L4 | 100% | **83%** | 69% | 95% | 98,4% | 3,13 s |
| exp-production-dev | production | A100 | 100% | 75% | 70% | 94% | 97,8% | 2,16 s |
| exp-address-rule-dev | production + reguła o adresie | A100 | 100% | 78% | 75% | 94% | 97,4% | 2,10 s |
| exp-official-dev | oficjalny format KIE (schemat z `""`) | A100 | 99% | 76% | 70% | 94% | 95,4% | 2,00 s |
| exp-official-address-dev | oficjalny format + adres rozbity na pola | A100 | 100% | 3% | 1% | 93% | 89,6% | 2,27 s |
| exp-official-address-nogrammar-dev | jw. bez wymuszania JSON gramatyką | A100 | 91% | 3% | 1% | 86% | 82,1% | 2,21 s |

Przebieg produkcyjny na L4 i na A100 różni się o 1 dokument (76% i 75%), co pokazuje skalę różnic
wynikających z samego sprzętu. Różnice rzędu kilku dokumentów na 100 nie są więc rozstrzygające.

## Wnioski

1. **Reguła o adresie z krajem** to jedyna zmiana z wyraźnym efektem na swoje pole: błędy adresów spadły
   z 32 do 19 (A100) i z 30 do 4 (L4, w zestawie z innymi regułami). Jednocześnie pogorszyła odczyt pozycji
   faktury (więcej pominiętych ilości i cen). Ponieważ pozycje są zapisywane przez aplikację, zmiany **nie
   wprowadzono** do produkcji.
2. **Reguły opisowe** (nie zgaduj wartości, numer dokumentu to nie NIP, ceny brutto na paragonach)
   model ignoruje, a reguła „nie zgaduj” pogorszyła odczyt IBAN (z 2 do 15 błędów).
3. **Oficjalny format promptu z karty modelu** (polecenie `请按下列JSON格式输出图中信息:` i schemat z `""`)
   nie poprawił wyników dla schematu faktury: model częściej zostawiał puste pola liczbowe pozycji.
4. **Adres rozbity na pola** (ulica, kod, miasto, kraj) bardzo pogorszył wynik: model wpisuje cały adres
   do pierwszego pola i powtarza fragmenty w kolejnych.
5. **Wymuszanie JSON gramatyką chroni wynik.** Bez niego 9% odpowiedzi to niepoprawny JSON, bo model nie
   escapuje cudzysłowu w opisach (np. `Monitor 34"`). Z gramatyką opis zostaje ucięty, ale faktura jest
   odczytana.
6. **Paragony** (5% zbioru) nie są poprawnie odczytywane w żadnym wariancie: model wpisuje NIP nabywcy jako
   numer dokumentu i ceny brutto jako netto. Rozwiązaniem byłaby osobna ścieżka dla paragonów.
7. **Sprzęt:** A100 (2,19 $/h) jest szybsza (ok. 2,1 s na dokument), ale L4 (0,69 $/h, ok. 3,2 s) jest
   ok. 2 razy tańsza w przeliczeniu na dokument (0,6 zamiast 1,3 $ za 1000 faktur).

**Decyzja:** konfiguracja produkcyjna pozostaje bez zmian. Prompt produkcyjny okazał się najlepszym
kompromisem dla tego modelu; żaden wariant nie poprawił wyniku bez pogorszenia innych pól zapisywanych
przez aplikację.

## Walidacja biznesowa (liczona na zapisanych wynikach, bez GPU)

Sprawdzono, ile błędnie odczytanych faktur oznaczyłyby proste reguły: netto + VAT = brutto,
suma pozycji = netto, ilość × cena = wartość, poprawność IBAN (mod 97).

| Zbiór | Błędne faktury oznaczone | Poprawne faktury oznaczone |
|---|---|---|
| roboczy (baseline-dev) | 5 / 24 | 2 / 76 (tylko IBAN) |
| testowy (baseline-test) | 10 / 64 | 7 / 136 (tylko IBAN) |

Reguły arytmetyczne nie dają fałszywych alarmów i wychwytują błędy kwot (głównie paragony), ale błędów
tekstowych (adresy, opisy) z definicji nie wykrywają. Oznaczenia z reguły IBAN dotyczą faktycznie błędnie
odczytanych numerów kont, których aplikacja nie zapisuje. Walidacja jest propozycją do wdrożenia po stronie
backendu (oznaczenie faktury „do weryfikacji”), bez zmiany danych zwracanych przez model.
