# Spotify Shop Bot

Prosty bot Discord z:
- `/setup` — tworzy kategorie, kanały i role;
- `/oferta` — pokazuje ofertę;
- `/cennik` — pokazuje cenę;
- `/ticket-panel` — wysyła przycisk do otwierania prywatnych ticketów;
- `/zamknij` — zamyka ticket;
- automatycznym powitaniem na kanale `#powitanie`.

## 1. Utwórz aplikację bota
1. Wejdź na https://discord.com/developers/applications
2. Kliknij **New Application**, nazwij ją `Spotify Shop Bot`.
3. W zakładce **Bot** wybierz **Add Bot**.
4. Skopiuj token i zachowaj go prywatnie. Nie wysyłaj go nikomu.
5. W zakładce **Bot** włącz **Server Members Intent**.
6. W zakładce **OAuth2 → URL Generator** zaznacz `bot` i `applications.commands`.
7. W uprawnieniach bota zaznacz: View Channels, Send Messages, Read Message History, Manage Channels, Manage Roles, Manage Messages.
8. Otwórz wygenerowany link i dodaj bota na swój serwer.

## 2. Uruchomienie na komputerze
Wymagany Python 3.10 lub nowszy.
1. Rozpakuj ZIP.
2. Zmień nazwę `.env.example` na `.env`.
3. Wklej token bota do `DISCORD_TOKEN=`.
4. Wklej ID serwera do `GUILD_ID=` (w Discordzie włącz Tryb deweloperski, kliknij serwer prawym i wybierz Kopiuj identyfikator).
5. Otwórz terminal w folderze bota i wykonaj:
   `python -m pip install -r requirements.txt`
6. Uruchom:
   `python bot.py`

Bot działa, dopóki program jest uruchomiony. Aby działał 24/7, potrzebny jest hosting.

## 3. Pierwsze użycie
Na serwerze użyj `/setup` (osoba uruchamiająca musi mieć uprawnienie Zarządzanie serwerem), a potem na kanale pomocy użyj `/ticket-panel`.

## Bezpieczeństwo
Nie zbieraj haseł do Spotify, kodów 2FA ani danych płatniczych w ticketach. Bot celowo przypomina o nieudostępnianiu danych logowania. Nigdy nie publikuj tokenu bota.
