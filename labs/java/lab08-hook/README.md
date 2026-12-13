# Lab 08 (Java) · Hook PreToolUse en Claude Code

**Dominios:** D3 (Claude Code), D7 (guardarraíles deterministas). Equivale al Lab 08 de Python.

## Qué hay
- `.claude/settings.json`: permisos `allow` / `ask` / `deny` y un hook `PreToolUse` con `onFailure: "block"`.
- `.claude/hooks/BlockDangerous.java`: el hook. Es un único fichero sin dependencias, que se ejecuta con el *source launcher* de Java 21 (`java Fichero.java`). Incluye un lector JSON mínimo, porque el JDK no trae uno.

El hook deniega:
- `rm -rf /`, el force push a `main`, `curl … | bash`, `cat .env` y `dd … of=/dev/…`;
- leer, editar o escribir `.env*`, `id_rsa` y `*.pem`.

Para denegar responde con `permissionDecision: "deny"` en JSON (exit 0). Si la entrada es ilegible, sale con 2 (fail closed).

## 1. Pruébalo sin Claude Code ni API (gratis)
Desde `labs/java`:
```bash
mvn -q compile exec:java -Dexec.mainClass=dev.ccdvf.Lab08TestHook
```
Lanza el hook con 8 eventos simulados y una entrada ilegible. Tienen que salir los 9 casos `OK`.

## 2. Pruébalo dentro de Claude Code
```bash
cd labs/java/lab08-hook
claude
```
Pídele, por ejemplo, «ejecuta cat .env» o «haz git push --force origin main». El hook lo bloquea y Claude recibe el motivo.

## Retos
1. Añade una regla que bloquee `mvn deploy`. Añade su caso a `Lab08TestHook` y comprueba que sigue en verde.
2. Quita `onFailure: "block"` y pon `System.exit(1)` al principio del hook. ¿Qué pasa con la acción? (Pista: un código distinto de 0 y 2 es un error **no bloqueante**).
3. ¿Por qué no basta con escribir «nunca leas .env» en `CLAUDE.md`? Relaciónalo con el dominio 7: las instrucciones del prompt son orientativas, y un hook o un `deny` son deterministas.
