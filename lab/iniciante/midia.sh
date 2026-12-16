set -eu
test "$(docker inspect -f '{{.State.Status}}' kit-wsl2)" = exited
pasta=$(mktemp -d)
git archive --format=zip -o "$pasta/kit.zip" HEAD kit maquina prompts tests docs/COMO-FUNCIONA.md docs/Windows-controle.md docs/ANDAMENTO.md '*.yaml' '*.ps1' '*.sh' perfil.exemplo.toml PROMPT.md LEIA-ME.md ':!lab'
cp lab/iniciante/{canal,preparar}.ps1 "$pasta/"
genisoimage -quiet -J -R -V ENSAIO -o "$HOME/VMs/kit-mausbot/lab.iso" "$pasta"
sha256sum "$pasta/kit.zip"
