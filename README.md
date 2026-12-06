# MyGradesISUTC

Aplicação desktop em Python e Tkinter para gerir cadeiras, avaliações, fichas e desempenho académico numa única janela.

## Funcionalidades

- Criar uma conta local no primeiro arranque e proteger os arranques seguintes com senha.
- Guardar a senha como hash com salt na base de dados local, nunca em texto simples.
- Criar, consultar, editar e apagar cadeiras, com nome, código e pontuação máxima.
- Cada cadeira tem uma escala própria de 800 pontos acumulados.
- Registar, editar e apagar avaliações dos tipos Mini Teste, Teste, Trabalho Laboratorial, Trabalho de investigação, Projecto final ou Opcional.
- Registar qualquer pontuação nas avaliações; os pontos acumulados são convertidos para uma nota provisória de 0 a 20, limitada a 20.
- Consultar um painel de desempenho por cadeira e indicadores gerais.
- Carregar documentos para cada cadeira, abrir ou remover anexos.
- Guardar cadeiras, avaliações e anexos numa base de dados SQLite local (`mygrades.db`); os documentos carregados ficam em `data/materiais/`.
- Importar automaticamente os registos de `dados.json` na primeira execução com a base de dados nova, sem apagar o ficheiro antigo.

## Executar

Na raiz do repositório, com Python 3 instalado:

```bash
python -m src.views.main
```

O programa usa Tkinter e SQLite, incluídos na maioria das instalações de Python.

## Criar executáveis

Os executáveis incluem os recursos visuais da pasta `src/assets`. A base SQLite e
os documentos do utilizador são criados e guardados numa pasta gravável do sistema:
`%LOCALAPPDATA%/MyGradesISUTC` no Windows e `~/.local/share/MyGradesISUTC` no Linux.
Estes dados não são incorporados no executável.
Para continuar com a base de dados já existente, copie `mygrades.db` e a pasta
`data/materiais/` para essa pasta antes da primeira abertura. Também é possível
colocar `dados.json` nessa pasta para a importação inicial.

Os builds devem ser feitos no sistema operativo de destino:

- Linux: `bash build_linux.sh` (gera `dist/MyGradesISUTC`).
- Windows: executar `build_windows.bat` (gera `dist\MyGradesISUTC.exe`).

O workflow GitHub Actions `Build desktop executables` também pode ser iniciado
manualmente ou por uma tag `v*`; publica os executáveis como artefactos separados
para Windows e Linux. PyInstaller não cria um executável Windows nativo a partir
de Linux.

No Linux, depois do build, execute `bash install_linux.sh` para instalar o
aplicativo e criar um ícone no menu de aplicações e, quando existir, no Ambiente
de trabalho. O atalho é instalado apenas para o utilizador atual.
