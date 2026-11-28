# Parches de marca GVenue® Remote sobre RustDesk 1.5.3. Cada reemplazo debe encontrarse exactamente una vez.
import sys, pathlib
R = pathlib.Path(sys.argv[1])
def rep(path, old, new, count=1):
    if path.endswith('.rc'):  # el .rc tiene «\0» literal (barra + cero), no el carácter NUL
        old, new = old.replace('\0', '\\0'), new.replace('\0', '\\0')
    p = R / path; s = p.read_text(encoding='utf-8')
    n = s.count(old)
    if n != count: sys.exit(f'{path}: esperaba {count}, hay {n}: {old[:60]!r}')
    p.write_text(s.replace(old, new), encoding='utf-8', newline='')
    print('ok', path)

# 1) Servidor incrustado: valores por defecto de GVenue, sobreescribibles al compilar (option_env!).
rep('libs/hbb_common/src/config.rs',
 'pub const RENDEZVOUS_SERVERS: &[&str] = &["rs-ny.rustdesk.com"];\npub const RS_PUB_KEY: &str = "OeVuKk5nlHiXp+APNn0Y3pC1Iwpwn44JGqrQCsWqmBw=";',
 '''// GVenue® Remote: servidor propio incrustado. Se puede cambiar al compilar con las variables
// RENDEZVOUS_SERVER, RS_PUB_KEY, RELAY_SERVER y API_SERVER (option_env!).
pub const RENDEZVOUS_SERVERS: &[&str] = &[match option_env!("RENDEZVOUS_SERVER") {
    Some(s) => s,
    None => "remote.gvenue.com.ar",
}];
pub const RS_PUB_KEY: &str = match option_env!("RS_PUB_KEY") {
    Some(s) => s,
    None => "YXDjptMw1sq9MQEVfw8p2815BxbR5kD5Q0KVweIK7zQ=",
};
pub const BUILTIN_RELAY_SERVER: &str = match option_env!("RELAY_SERVER") {
    Some(s) => s,
    None => "remote.gvenue.com.ar",
};
pub const BUILTIN_API_SERVER: &str = match option_env!("API_SERVER") {
    Some(s) => s,
    None => "https://remote.gvenue.com.ar",
};''')
# Nombre interno (rutas, servicio, esquema de URL): sin ® ni espacios.
rep('libs/hbb_common/src/config.rs',
 'pub static ref APP_NAME: RwLock<String> = RwLock::new("RustDesk".to_owned());',
 'pub static ref APP_NAME: RwLock<String> = RwLock::new("GVenueRemote".to_owned());')
rep('libs/hbb_common/src/config.rs',
 'pub static ref ORG: RwLock<String> = RwLock::new("com.carriez".to_owned());',
 'pub static ref ORG: RwLock<String> = RwLock::new("ar.com.gvenue".to_owned());')

# 2) API por defecto = la agenda de GVenue.
rep('src/common.rs',
 '''            return format!("http://{}", s);
        }
    }
    "https://admin.rustdesk.com".to_owned()''',
 '''            return format!("http://{}", s);
        }
    }
    config::BUILTIN_API_SERVER.to_owned()''')
# Con nuestro server incrustado (o el mismo host cargado a mano) la API es https://remote.gvenue.com.ar,
# no http://host:21114.
rep('src/common.rs',
 '''    if !api.is_empty() {
        return api.to_owned();
    }
    let s0 = get_custom_rendezvous_server(custom);''',
 '''    if !api.is_empty() {
        return api.to_owned();
    }
    let s0 = get_custom_rendezvous_server(custom);
    if s0.is_empty() || s0 == config::RENDEZVOUS_SERVERS[0] {
        return config::BUILTIN_API_SERVER.to_owned();
    }''')
# Nombre visible con ®.
rep('src/common.rs',
 '''#[inline]
pub fn is_rustdesk() -> bool {''',
 '''/// Nombre visible (ventanas, textos): «GVenue® Remote». El interno (APP_NAME) no lleva ® ni espacios.
#[inline]
pub fn get_app_display_name() -> String {
    let n = get_app_name();
    if n == "GVenueRemote" {
        "GVenue® Remote".to_owned()
    } else {
        n
    }
}

#[inline]
pub fn is_rustdesk() -> bool {''')
rep('src/lang.rs', 'let app_name = crate::get_app_name();\n                if !app_name.contains("RustDesk") {',
    'let app_name = crate::common::get_app_display_name();\n                if !app_name.contains("RustDesk") {')

# 3) Relay por defecto.
rep('src/rendezvous_mediator.rs',
 '''        if relay_server.is_empty() {
            relay_server = crate::increase_port(&self.host, 1);
        }
        relay_server
    }''',
 '''        if relay_server.is_empty() && self.host == config::RENDEZVOUS_SERVERS[0] {
            relay_server = config::BUILTIN_RELAY_SERVER.to_owned();
        }
        if relay_server.is_empty() {
            relay_server = crate::increase_port(&self.host, 1);
        }
        relay_server
    }''')

# 4) Flutter: títulos de ventana con el nombre visible.
rep('flutter/lib/common.dart',
 '''String getWindowName({WindowType? overrideType}) {
  final name = bind.mainGetAppNameSync();''',
 '''/// GVenue® Remote: nombre visible (el interno no lleva ® ni espacios).
String gvDisplayName() {
  final n = bind.mainGetAppNameSync();
  return n == 'GVenueRemote' ? 'GVenue® Remote' : n;
}

String getWindowName({WindowType? overrideType}) {
  final name = gvDisplayName();''')
rep('flutter/lib/main.dart',
 '''              ? '${bind.mainGetAppNameSync()} Web Client V2 (Preview)'
              : bind.mainGetAppNameSync(),''',
 '''              ? '${gvDisplayName()} Web Client V2 (Preview)'
              : gvDisplayName(),''')

# 5) «Acerca de»: links de GVenue + crédito y fuente AGPL.
F = 'flutter/lib/desktop/pages/desktop_setting_page.dart'
rep(F, "launchUrlString('https://rustdesk.com/privacy.html');", "launchUrlString('https://gvenue.com.ar/legal/');")
rep(F, '''                    launchUrlString('https://rustdesk.com');
                  },
                  child: Text(
                    translate('Website'),''', '''                    launchUrlString('https://soporte.gvenue.com.ar/remoto');
                  },
                  child: Text(
                    translate('Website'),''')
rep(F, '''                  ).marginSymmetric(vertical: 4.0)),
              Container(
                decoration: const BoxDecoration(color: Color(0xFF2c8cff)),''', '''                  ).marginSymmetric(vertical: 4.0)),
              InkWell(
                  onTap: () {
                    launchUrlString('https://github.com/GozziDEV/gvenue-remote');
                  },
                  child: Text(
                    'Código fuente (AGPL-3.0) · basado en RustDesk',
                    style: linkStyle,
                  ).marginSymmetric(vertical: 4.0)),
              Container(
                decoration: const BoxDecoration(color: Color(0xFF08080A)),''')
rep(F, '''                          Text(
                            'Copyright © ${DateTime.now().toString().substring(0, 4)} Purslane Tech Pte. Ltd.\\n$license',
                            style: const TextStyle(color: Colors.white),
                          ),
                          Text(
                            translate('Slogan_tip'),
                            style: TextStyle(
                                fontWeight: FontWeight.w800,
                                color: Colors.white),
                          )''', '''                          Text(
                            'GVenue® Remote — soporte remoto de GVenue®, por servidor propio.',
                            style: TextStyle(
                                fontWeight: FontWeight.w800,
                                color: Color(0xFF5CF2D9)),
                          ),
                          Text(
                            'Basado en RustDesk · Copyright © ${DateTime.now().toString().substring(0, 4)} Purslane Tech Pte. Ltd.\\n$license\\nVersión modificada por GVenue®, bajo la misma licencia AGPL-3.0: github.com/GozziDEV/gvenue-remote',
                            style: const TextStyle(color: Color(0xFFF4F4EF)),
                          ),''')

# 6) .msi: no borrar el crédito de Purslane de la licencia.
rep('res/msi/preprocess.py',
 'license_content = re.sub(r"Purslane(?: Tech Pte\\.)? Ltd", app_name, license_content, flags=re.IGNORECASE)',
 'pass  # GVenue® Remote: se mantiene el crédito original (AGPL-3.0)')

# 7) Ventana principal: el runner busca/titula la ventana con este nombre => el visible.
rep('src/flutter.rs', 'let name = crate::platform::wide_string(&crate::get_app_name());',
    'let name = crate::platform::wide_string(&crate::common::get_app_display_name());')
rep('src/core_main.rs', '''            &crate::platform::FLUTTER_RUNNER_WIN32_WINDOW_CLASS,
            &crate::get_app_name(),''', '''            &crate::platform::FLUTTER_RUNNER_WIN32_WINDOW_CLASS,
            &crate::common::get_app_display_name(),''')
# 8) Datos del .exe (Propiedades → Detalles). Ojo: el .rc lleva «\0» literal => en Python "\\0".
def rc(s): return s.replace('"\0"', '"\\0"')
rep('flutter/windows/runner/Runner.rc', '''            VALUE "CompanyName", "Purslane Tech Pte. Ltd." "\0"
            VALUE "FileDescription", "RustDesk Remote Desktop" "\0"''', '''            VALUE "CompanyName", "GVenue" "\0"
            VALUE "FileDescription", "GVenue® Remote" "\0"''')
rep('flutter/windows/runner/Runner.rc', '''            VALUE "InternalName", "rustdesk" "\0"
            VALUE "LegalCopyright", "Copyright © 2026 Purslane Tech Pte. Ltd. All rights reserved." "\0"
            VALUE "OriginalFilename", "rustdesk.exe" "\0"
            VALUE "ProductName", "RustDesk" "\0"''', '''            VALUE "InternalName", "GVenueRemote" "\0"
            VALUE "LegalCopyright", "AGPL-3.0. Basado en RustDesk, © 2026 Purslane Tech Pte. Ltd. Modificado por GVenue." "\0"
            VALUE "OriginalFilename", "GVenueRemote.exe" "\0"
            VALUE "ProductName", "GVenue® Remote" "\0"''')

# 9) Sesión iniciada en la agenda + hbbs OSS (lejianwen/rustdesk-api#514): «Failed to secure tcp: deadline has elapsed».
#    El hbbs gratis no usa el token: a nuestro server no se le manda; y si igual no hay KeyExchange, socket nuevo sin cifrar.
def parche_514():
    rep('src/client.rs', '''        let switch_code = interface.get_switch_code();
        let legacy_secure = !key.is_empty() && (!token.is_empty() || !switch_code.is_empty());''',
    '''        // GVenue® Remote: el hbbs OSS de GVenue no hace el KeyExchange que espera un cliente con
        // sesión iniciada en la agenda (lejianwen/rustdesk-api#514) y tampoco usa ese token:
        // a nuestro servidor no se le manda.
        let mut token = token;
        if rendezvous_server.split(':').next() == Some(RENDEZVOUS_SERVERS[0]) {
            token.clear();
        }
        let switch_code = interface.get_switch_code();
        let legacy_secure = !key.is_empty() && (!token.is_empty() || !switch_code.is_empty());''')
    rep('src/client.rs', '''        if !exchanged && legacy_secure {
            secure_tcp(&mut socket, &key)
                .await
                .map_err(|e| anyhow!("Failed to secure tcp: {}", e))?;
        }''', '''        if !exchanged && legacy_secure {
            if let Err(e) = secure_tcp(&mut socket, &key).await {
                // GVenue® Remote (#514): hbbs sin KeyExchange. Socket nuevo y sin token, en vez de cortar.
                log::warn!("Failed to secure tcp with {}: {}, retrying without token", rendezvous_server, e);
                socket = connect_tcp(&*rendezvous_server, CONNECT_TIMEOUT).await?;
                my_addr = socket.local_addr();
                token.clear();
            }
        }''')
parche_514()

# 10) Más de #514/#482 (pedido de la sesión del servidor, 28-nov): el hbbs OSS 1.1.16 nunca manda KeyExchange.
#     a) key_exchange(): un timeout esperando el KeyExchange = «servidor viejo» (Ok(false)), no error.
#     b) Con NUESTRO servidor no se intenta la señalización WebRTC cifrada (secure_tcp_required esperaría 18 s
#        para nada): se descarta la oferta WebRTC de entrada y se hace el punch/relay de siempre.
def parche_10():
    rep('src/common.rs', '''    match timeout(READ_TIMEOUT, conn.next()).await? {''',
    '''    // GVenue® Remote (#514/#482): el hbbs OSS no manda KeyExchange; esperar de más = servidor viejo, no error.
    let next = match timeout(READ_TIMEOUT, conn.next()).await {
        Ok(next) => next,
        Err(_) => {
            log::warn!("rendezvous server sent no key exchange, continuing as a legacy server");
            return Ok(false);
        }
    };
    match next {''')
    rep('src/client.rs', '''        let carries_offer = webrtc_offerer.as_ref().and_then(|g| g.stream()).is_some();''',
    '''        // GVenue® Remote (#514): nuestro hbbs OSS no cifra la señalización WebRTC; sin esperar, sin WebRTC.
        if rendezvous_server.split(':').next() == Some(RENDEZVOUS_SERVERS[0]) {
            webrtc_offerer = None;
        }
        let carries_offer = webrtc_offerer.as_ref().and_then(|g| g.stream()).is_some();''')
parche_10()

# 11) 28-nov (Javier: «agregar el logo y banner»): banner GVenue® sin degradés, teal en vez de azul,
#     sin la sugerencia «configure su propio servidor», datos del .exe portable y banner del repo.
def parche_11():
    H = 'flutter/lib/desktop/pages/desktop_home_page.dart'
    rep(H, '''              decoration: BoxDecoration(
                  gradient: LinearGradient(
                begin: Alignment.centerLeft,
                end: Alignment.centerRight,
                colors: [
                  Color.fromARGB(255, 226, 66, 188),
                  Color.fromARGB(255, 244, 114, 124),
                ],
              )),
              padding: EdgeInsets.all(20),''', '''              decoration: const BoxDecoration(
                  color: Color(0xFF15151A),
                  border: Border(
                      left: BorderSide(color: Color(0xFF5CF2D9), width: 4))),
              padding: EdgeInsets.all(20),''')
    rep(H, '''      ),
    ];
    if (isIncomingOnly) {
      children.addAll([''', '''      ),
      _gvBanner(),
    ];
    if (isIncomingOnly) {
      children.addAll([''')
    rep(H, '''  Widget buildHelpCards(String updateUrl) {''', '''  /// Banner de GVenue® Remote en la columna izquierda: soporte y link a la página.
  Widget _gvBanner() {
    // Un renglón por texto, que se achica si no entra: la dirección no se corta.
    Widget oneLine(String text, TextStyle style) => FittedBox(
        fit: BoxFit.scaleDown,
        alignment: Alignment.centerLeft,
        child: Text(text, maxLines: 1, softWrap: false, style: style));
    return InkWell(
      onTap: () async =>
          await launchUrl(Uri.parse('https://soporte.gvenue.com.ar/remoto')),
      child: Container(
        width: double.infinity,
        margin: const EdgeInsets.fromLTRB(12, 18, 12, 12),
        padding: const EdgeInsets.all(12),
        decoration: BoxDecoration(
            color: const Color(0xFF08080A),
            borderRadius: BorderRadius.circular(10)),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(children: [
              loadIcon(24),
              const SizedBox(width: 8),
              Expanded(
                child: oneLine(
                    'Soporte GVenue®',
                    const TextStyle(
                        color: Color(0xFFF4F4EF),
                        fontWeight: FontWeight.bold,
                        fontSize: 13)),
              ),
            ]),
            const SizedBox(height: 8),
            oneLine('soporte.gvenue.com.ar',
                const TextStyle(color: Color(0xFF5CF2D9), fontSize: 12)),
          ],
        ),
      ),
    );
  }

  Widget buildHelpCards(String updateUrl) {''')

    rep('src/lang/es.rs', '"Sin itiquetar"', '"Sin etiquetar"')

    C = 'flutter/lib/common.dart'
    rep(C, 'static const Color accent =Color(0xFF0071FF);', 'static const Color accent = Color(0xFF0E9C88);')
    rep(C, 'static const Color accent50 = Color(0x770071FF);', 'static const Color accent50 = Color(0x770E9C88);')
    rep(C, 'static const Color accent80 = Color(0xAA0071FF);', 'static const Color accent80 = Color(0xAA0E9C88);')
    rep(C, 'static const Color idColor = Color(0xFF00B6F0);', 'static const Color idColor = Color(0xFF0E9C88);')
    rep(C, 'static const Color button = Color(0xFF2C8CFF);', 'static const Color button = Color(0xFF0E9C88);')
    rep(C, '  return Color(0xFF2C8CFF);', '  return Color(0xFF0E9C88);')
    T = 'flutter/lib/desktop/widgets/titlebar_widget.dart'
    rep(T, 'const backgroundStartColor = Color(0xFF0583EA);', 'const backgroundStartColor = Color(0xFF08080A);')
    rep(T, 'const backgroundEndColor = Color(0xFF0697EA);', 'const backgroundEndColor = Color(0xFF08080A);')
    rep('flutter/lib/desktop/pages/server_page.dart', '''            Color(0xff00bfe1),
            Color(0xff0071ff),''', '''            Color(0xff08080a),
            Color(0xff08080a),''')

    # Nuestro servidor incrustado no es el público de RustDesk.
    rep('src/common.rs', '''pub fn using_public_server() -> bool {
    crate::get_custom_rendezvous_server(get_option("custom-rendezvous-server")).is_empty()
}''', '''pub fn using_public_server() -> bool {
    // GVenue® Remote: sin servidor cargado a mano se usa el nuestro, que no es el público de RustDesk.
    is_public(config::RENDEZVOUS_SERVERS[0])
        && crate::get_custom_rendezvous_server(get_option("custom-rendezvous-server")).is_empty()
}''')

    # Propiedades del .exe portable (el que se descarga) y de la librería.
    rep('libs/portable/Cargo.toml', 'description = "RustDesk Remote Desktop"', 'description = "GVenue® Remote"')
    for f in ['libs/portable/Cargo.toml', 'Cargo.toml']:
        rep(f, 'LegalCopyright = "Copyright © 2026 Purslane Tech Pte. Ltd. All rights reserved."',
            'LegalCopyright = "AGPL-3.0. Basado en RustDesk, © 2026 Purslane Tech Pte. Ltd. Modificado por GVenue."\nCompanyName = "GVenue"')
        rep(f, 'ProductName = "RustDesk"', 'ProductName = "GVenue® Remote"')
        rep(f, 'OriginalFilename = "rustdesk.exe"', 'OriginalFilename = "GVenueRemote.exe"')
        rep(f, 'FileDescription = "RustDesk Remote Desktop"', 'FileDescription = "GVenue® Remote"')

    rep('README.md', '<img src="res/logo-header.svg" alt="RustDesk - Your remote desktop"><br>',
        '<img src="docs/gvenue-banner.png" alt="GVenue® Remote"><br>')
parche_11()

def sub(path, pattern, new):
    import re
    p = R / path; s = p.read_text(encoding='utf-8')
    s2, n = re.subn(pattern, new, s, flags=re.S)
    if n != 1: sys.exit(f'{path}: esperaba 1, hay {n}: {pattern[:60]!r}')
    p.write_text(s2, encoding='utf-8', newline='')
    print('ok', path)

# 12) 28-nov (Javier: «sí, sumalo»): aviso de versión nueva + botón «Actualizar».
#     Reusa el actualizador firmado de RustDesk, apuntado a nuestro repo y con nuestra clave.
def parche_12():
    C = 'src/common.rs'
    rep(C, '''pub fn check_software_update() {
    if is_custom_client() {
        return;
    }''', '''/// GVenue® Remote: tag con el que se compiló (gvr-1.5.3-N); vacío = compilación sin release.
const GVR_RELEASE_TAG: Option<&str> = option_env!("GVR_RELEASE_TAG");
/// Qué versión está ofrecida: la decide nuestra web, así una entrega no llega sola a todos.
const GVR_UPDATE_CHECK_URL: &str = "https://soporte.gvenue.com.ar/remoto?version=1";

/// «gvr-1.5.3-4» -> (1, 5, 3, 4). None si no es un tag nuestro.
fn gvr_version(release_id: &str) -> Option<(u16, u16, u16, u16)> {
    let (base, build) = release_id.strip_prefix("gvr-")?.split_once('-')?;
    let mut n = Vec::new();
    for part in base.split('.').chain(std::iter::once(build)) {
        if part.is_empty() || !part.bytes().all(|c| c.is_ascii_digit()) {
            return None;
        }
        n.push(part.parse::<u16>().ok()?);
    }
    match n[..] {
        [a, b, c, d] => Some((a, b, c, d)),
        _ => None,
    }
}

pub fn check_software_update() {
    if gvr_version(GVR_RELEASE_TAG.unwrap_or_default()).is_none() {
        return;
    }''')
    rep(C, '["rustdesk", "rustdesk", "releases", "tag", release_id] => *release_id,',
        '["GozziDEV", "gvenue-remote", "releases", "tag", release_id] => *release_id,')
    rep(C, '["rustdesk", "rustdesk", "releases", "tag", release_id, ""] => *release_id,',
        '["GozziDEV", "gvenue-remote", "releases", "tag", release_id, ""] => *release_id,')
    sub(C, r'(pub\(crate\) fn display_version_from_release_id\(release_id: &str\) -> ResultType<String> \{\n).*?\n\}\n',
        r'''\1    if gvr_version(release_id).is_none() {
        bail!("Release id is not a stable display version: {}", release_id);
    }
    Ok(release_id.trim_start_matches("gvr-").to_owned())
}
''')
    rep(C, '''    let latest_release_version = display_version_from_release_id(&release_id)?;

    if get_version_number(&latest_release_version) > get_version_number(crate::VERSION) {''',
        '''    let latest = gvr_version(&release_id);

    if latest > gvr_version(GVR_RELEASE_TAG.unwrap_or_default()) {''')
    rep(C, '''    let (request, url) =
        hbb_common::version_check_request(hbb_common::VER_TYPE_RUSTDESK_CLIENT.to_string());''',
        '''    // GVenue® Remote: un GET a nuestra web, sin mandar ningún dato del equipo.
    let url = GVR_UPDATE_CHECK_URL.to_string();''')
    rep(C, 'match client.post(&url).json(&request).send().await\n    {', 'match client.get(&url).send().await\n    {')
    rep(C, 'match client.post(&url).json(&request).send().await {', 'match client.get(&url).send().await {')

    A = 'src/updater/artifact.rs'
    rep(A, 'format!("https://github.com/rustdesk/rustdesk/releases/download/{release_id}/");',
        'format!("https://github.com/GozziDEV/gvenue-remote/releases/download/{release_id}/");')
    rep(A, 'format!("{expected_artifact_url_prefix}rustdesk-update.json");',
        'format!("{expected_artifact_url_prefix}gvr-update.json");')
    rep(A, '''    if owner != "rustdesk"
        || repo != "rustdesk"''', '''    if owner != "GozziDEV"
        || repo != "gvenue-remote"''')

    # Solo valen actualizaciones firmadas con NUESTRA clave (la privada vive en kvm).
    sub('src/update_metadata.rs', r'const TRUSTED_UPDATE_KEYS: &\[TrustedUpdateKey\] = &\[TrustedUpdateKey \{.*?\n\}\];',
        '''const TRUSTED_UPDATE_KEYS: &[TrustedUpdateKey] = &[TrustedUpdateKey {
    key_id: "gvenue-2026",
    algorithm: SIGNATURE_ALGORITHM,
    public_key: [
        211, 0, 8, 238, 251, 230, 132, 150, 39, 255, 117, 7, 197, 88, 75, 233, 231, 190, 42, 241,
        0, 194, 175, 25, 229, 155, 175, 228, 204, 7, 33, 191,
    ],
}];''')

    H = 'flutter/lib/desktop/pages/desktop_home_page.dart'
    sub(H, r"    if \(!bind\.isCustomClient\(\) &&\n        updateUrl\.isNotEmpty &&\n        !isCardClosed &&\n        bind\.mainUriPrefixSync\(\)\.contains\('rustdesk'\)\) \{.*?\n    \}\n(    if \(systemError\.isNotEmpty\))",
        r'''    // GVenue® Remote: solo se ofrece una entrega de nuestro repo (y se instala solo si la firma es nuestra).
    if (updateUrl.startsWith(
            'https://github.com/GozziDEV/gvenue-remote/releases/tag/') &&
        !isCardClosed) {
      final isToUpdate = isWindows && bind.mainIsInstalled();
      final version = bind.mainGetNewVersion().replaceFirst('gvr-', '');
      return buildInstallCard(
          "Status",
          'Hay una versión nueva de GVenue® Remote ($version).',
          isToUpdate ? 'Update' : 'Download', () async {
        if (isToUpdate) {
          handleUpdate(updateUrl);
        } else {
          await launchUrl(Uri.parse('https://soporte.gvenue.com.ar/remoto'));
        }
      }, closeButton: true);
    }
\1''')

    W = '.github/workflows/gvenue-windows.yml'
    rep(W, '  VERSION: "1.5.3"\n', '  VERSION: "1.5.3"\n  # Queda grabado en el programa: con esto sabe si la web ofrece una más nueva.\n  GVR_RELEASE_TAG: ${{ inputs.release-tag }}\n')
    rep('flutter/lib/common.dart', '    if (!bind.isCustomClient()) {\n      platformFFI.registerEventHandler(\n          kCheckSoftwareUpdateFinish',
        "    // GVenue® Remote es «custom» para RustDesk, pero busca versiones en nuestra web.\n    if (!bind.isCustomClient() || bind.mainGetAppNameSync() == 'GVenueRemote') {\n      platformFFI.registerEventHandler(\n          kCheckSoftwareUpdateFinish")
parche_12()

# 13) 28-nov: en la app de autenticación (Authy) se ve «GVenue® Remote», no «RustDesk».
rep('src/auth_2fa.rs', 'const ISSUER: &str = "RustDesk";', 'const ISSUER: &str = "GVenue® Remote";')
