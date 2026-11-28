# GVenue® Remote — cambios sobre RustDesk 1.5.3

Base: tag `1.5.3` de https://github.com/rustdesk/rustdesk (commit 95cca3f). Licencia AGPL-3.0 (sin cambios).

| Archivo | Cambio |
|---|---|
| `libs/hbb_common/` | El submódulo pasa a ser carpeta del repo (hbb_common @ fae47e0). `src/config.rs`: servidor, relay, API y clave por defecto de GVenue, leídos con `option_env!`; `APP_NAME` = `GVenueRemote`. |
| `src/common.rs` | API por defecto = `BUILTIN_API_SERVER`; `get_app_display_name()` = «GVenue® Remote». |
| `src/lang.rs`, `src/flutter.rs`, `src/core_main.rs` | Textos y título de ventana con el nombre visible. |
| `src/rendezvous_mediator.rs` | Relay por defecto = `BUILTIN_RELAY_SERVER`. |
| `flutter/lib/…` | Título de ventana y «Acerca de» (links de GVenue, crédito a RustDesk y link a este código). |
| `flutter/windows/runner/Runner.rc` | Datos del .exe. |
| `res/*.png`, `res/*.ico`, `flutter/assets/` | Íconos y logo de GVenue® Remote. |
| `flutter/lib/…desktop_home_page.dart`, colores | Banner «Soporte GVenue®», sin degradés, teal en vez de azul; sin la sugerencia de «servidor propio». |
| `libs/portable/Cargo.toml`, `Cargo.toml` | Datos del .exe descargable. |
| `res/msi/preprocess.py` | No borra el crédito original de la licencia del .msi. |
| `.github/workflows/gvenue-windows.yml` | Compila Windows x64 (exe portable + msi), sin firma. Se sacaron los workflows automáticos de RustDesk. |

Compilar: Actions → «GVenue Remote · Windows x64» → Run workflow (con `release-tag`, ej. `gvr-1.5.3-1`, publica un Release).
