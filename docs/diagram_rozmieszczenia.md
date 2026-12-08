# Diagram rozmieszczenia - opis

Diagram (`diagram_rozmieszczenia.mmd`) przedstawia wdrożenie systemu w obecnej postaci: dwa stosy
docker-compose na jednym serwerze oraz model OCR w chmurze RunPod. Wszystkie elementy i połączenia
zweryfikowano z kodem, plikami Dockerfile, docker-compose oraz konfiguracją poda w API RunPod.

## Węzły

- **Komputer użytkownika** - przeglądarka uruchamia aplikację Angular (SPA).
- **Serwer aplikacji** - Docker Engine z dwoma stosami docker-compose. Działają na jednym hoście, bo backend
  łączy się z mikroserwisem OCR i MinIO przez `host.docker.internal`.
  - `invoice-system`: nginx (pliki statyczne Angulara, :4200), Spring Boot na Temurin JRE 21 (:8081),
    PostgreSQL 17 (:5432).
  - `ocr-microservice`: FastAPI na Uvicorn (:8000), proces roboczy Celery, Redis 7 (:6379), MinIO (:9000)
    z bucketami `invoices` i `reports`.
- **Chmura RunPod** - REST API RunPod oraz pod z GPU NVIDIA, na którym działa `llama.cpp:server-cuda` (:8080)
  z modelem GLM-OCR Q8_0 (GGUF) i adapterem wizyjnym mmproj, wczytywanymi z wolumenu sieciowego `/workspace`.

## Połączenia

Linie nie mają grotów - w UML ścieżka komunikacji jest asocjacją, a kierunek opisuje etykieta.

| Od | Do | Protokół | Cel |
|---|---|---|---|
| Przeglądarka | nginx | HTTP :4200 | pobranie aplikacji (nginx nie przekierowuje zapytań) |
| Przeglądarka | Spring Boot | REST + JWT :8081 | logowanie, faktury, obieg dokumentów (token dokleja interceptor) |
| Przeglądarka | FastAPI | REST + JWT :8000 | status i sterowanie podem (rola ADMIN), raporty (token wydany przez Spring Boot) |
| Przeglądarka | MinIO | HTTP :9000 | pobranie wygenerowanego raportu XLSX |
| Spring Boot | PostgreSQL | JDBC :5432 | dane aplikacji |
| Spring Boot | MinIO | S3 API :9000 | zapis i odczyt skanów faktur (bucket `invoices`) |
| Spring Boot | FastAPI | REST + klucz API :8000 | zlecenie odczytu faktury (nagłówek `X-API-Key`) |
| FastAPI | Redis | :6379 | dodanie zadania do kolejki Celery, ID poda |
| FastAPI | PostgreSQL | SQL :5432 | dane do raportów |
| FastAPI | MinIO | S3 API :9000 | zapis raportu (bucket `reports`) |
| FastAPI | RunPod API | HTTPS | uruchamianie i zatrzymywanie poda |
| Worker | Redis | :6379 | pobranie zadania, odczyt ID poda |
| Worker | MinIO | S3 API :9000 | pobranie skanu faktury |
| Worker | model na podzie | HTTPS (API zgodne z OpenAI, proxy RunPod) | odczyt danych z faktury |
| Worker | RunPod API | HTTPS | odnalezienie poda, gdy jego ID nie ma w Redisie |
| Worker | Spring Boot | REST + klucz API :8081 | webhook z odczytanymi danymi (nagłówek `X-API-Key`) |
| RunPod API | pod | - | tworzenie, uruchamianie, zatrzymywanie poda |

## Przepływ odczytu faktury

1. Użytkownik wgrywa fakturę; Spring Boot zapisuje plik w MinIO i rekord w PostgreSQL.
2. Spring Boot zleca odczyt w FastAPI, które odpowiada od razu (202) i umieszcza zadanie w Redisie.
3. Worker pobiera zadanie, odczytuje ID poda (Redis lub API RunPod) i pobiera skan z MinIO.
4. Worker wysyła obraz do modelu GLM-OCR na podzie, waliduje odpowiedź i odsyła wynik webhookiem do Spring Boot.
5. Spring Boot zapisuje odczytane dane w PostgreSQL; użytkownik weryfikuje je w aplikacji.

## Pominięte celowo

- **Elementy opcjonalne** - Celery beat (harmonogram start/stop poda w dni robocze, profil `scheduler`,
  włączany jawnie, bo uruchamia płatny GPU), lokalny `llama-server` (tryb testowy na własnym GPU, używany,
  gdy nie ustawiono klucza RunPod) i kontener `minio-seed` (dane demonstracyjne, profil `demo`).
