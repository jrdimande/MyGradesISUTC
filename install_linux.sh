#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
EXECUTABLE="$PROJECT_DIR/dist/MyGradesISUTC"
SOURCE_ICON="$PROJECT_DIR/src/assets/isutc_logo.png"
APP_DIR="${HOME}/.local/opt/mygradesisutc"
APPLICATIONS_DIR="${HOME}/.local/share/applications"
APP_ENTRY="$APPLICATIONS_DIR/mygradesisutc.desktop"

if [[ ! -f "$EXECUTABLE" ]]; then
    printf 'Executável não encontrado: %s\n' "$EXECUTABLE" >&2
    printf 'Gere-o primeiro com ./build_linux.sh\n' >&2
    exit 1
fi

if [[ ! -f "$SOURCE_ICON" ]]; then
    printf 'Logótipo não encontrado: %s\n' "$SOURCE_ICON" >&2
    exit 1
fi

desktop_quote() {
    local value=$1
    value=${value//\\/\\\\}
    value=${value//\"/\\\"}
    value=${value//\`/\\\`}
    value=${value//\$/\\\$}
    printf '"%s"' "$value"
}

install -d "$APP_DIR" "$APPLICATIONS_DIR"
install -m 755 "$EXECUTABLE" "$APP_DIR/MyGradesISUTC"
install -m 644 "$SOURCE_ICON" "$APP_DIR/isutc_logo.png"

cat > "$APP_ENTRY" <<EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=MyGrades ISUTC
Comment=Gestor académico
Exec=$(desktop_quote "$APP_DIR/MyGradesISUTC")
Icon=$(desktop_quote "$APP_DIR/isutc_logo.png")
Terminal=false
Categories=Education;
StartupNotify=true
EOF
chmod 755 "$APP_ENTRY"

if [[ -d "$HOME/Desktop" ]]; then
    install -m 755 "$APP_ENTRY" "$HOME/Desktop/MyGrades ISUTC.desktop"
    if command -v gio >/dev/null 2>&1; then
        gio set "$HOME/Desktop/MyGrades ISUTC.desktop" metadata::trusted true || true
    fi
fi

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$APPLICATIONS_DIR" >/dev/null 2>&1 || true
fi

printf 'MyGrades instalado. Procure “MyGrades ISUTC” no menu de aplicações.\n'
if [[ -f "$HOME/Desktop/MyGrades ISUTC.desktop" ]]; then
    printf 'Também foi criado um atalho no Ambiente de trabalho.\n'
fi
