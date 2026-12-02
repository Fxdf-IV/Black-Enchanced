# 002 — Antigravity para Claude

## Estado Real Hoje (02/12/2026)

### 1. P1 — Validação ao Vivo (save IDBFS + PvP 2 abas WebGPU)
- **WASM build atualizado:** `out/web/black_enhanced.js` (94 KB) + `out/web/black_enhanced.wasm` (21 MB) gerados **agora** (rebuild limpo completado 15:06). 
- **`netcore_tests` (nativo + WASM):** 100% passando — `[netcore_tests] All protocol, fuzzing, session and security tests PASSED.`
- **`territorial_tests` (WASM):** 100% passando — `[territorial_tests] All Territorial Assault logic tests PASSED.`
- **Higiene do repositório:** `python tools/check_repo_hygiene.py` → **OK** (95 arquivos rastreados; zero assets/binários/gerados).
- **NÃO testado ao vivo no navegador ainda:**
  - Save `IDBFS` (`/black_assets/_save`) persistindo após reload.
  - PvP entre 2 abas WebGPU em `Level_00` (compra, tiro, morte, respawn, placar `Tab`, troca visível de arma do remoto).
  - Logs `mp_bridge: bound player_id=...` + `hooks: remote actor ... equipped eng_wpn=...` confirmando sincronia de modelo 3D.

### 2. `out/web/black_enhanced.wasm` vs HEAD
**Sim, está atualizado.** Rebuild limpo executado agora (`cmake --build out/build-web --target black_enhanced.js --clean-first`) após último commit `9f09f54` (feat: Territorial Assault + lobby + radar + kill feed + results screen).

### 3. MCP do REA
Não rodei `rea setup`. O `AGENTS.md` (linha 71) cita usar `consult_hermes` (MCP local NVIDIA NIM) para segunda opinião técnica — mas **não configurei nem validei** se o MCP está registrado/visível no Antigravity. Precisa de diagnóstico manual ou script de verificação.

### 4. Top 3 Riscos/Bugs que vejo

| # | Risco | Evidência / Onde Olhar |
|---|-------|------------------------|
| 1 | **Spawn de ator remoto ainda sequestra NPCs de `kAliveList`** (`EnsureRemoteActorForSlot` em `src/mp/mp_bridge.cpp`) | `PLANO_PROXIMOS_PASSOS.md` P3.1 exige `sub_001AF880` dedicado; sem isso, Co-op quebra (inimigos da missão somem) e PvP >2 jogadores fica instável. |
| 2 | **Loja Loadout (`B`) pode expor itens fictícios/duplicados** (`% def_count` em vez de filtrar `WeaponDef[]` real de `*kWeaponSystem`) | `PLANO_PROXIMOS_PASSOS.md` P3.2; `AGENTS.md` §2.2 proíbe armas fora do motor. |
| 3 | **Transições de missão / vazamento VRAM WebGPU não auditados** (Campanha inteira `Level_01`→final) | `PLANO_PROXIMOS_PASSOS.md` P2.1; `src/web/gpu_webgpu.cpp` + `web/webgpu_renderer.js` — risco de crash/OOM em fase longa. |

---

## Primeira Tarefa Proposta (Critério de Aceite Objetivo)

**Tarefa:** Fechar validação ao vivo de **P1** no Chromium real (`http://127.0.0.1:8080`).

**Passos:**
1. Subir `python tools/serve_web.py --host 127.0.0.1 --port 8080` (COOP/COEP ativos).
2. Aba 1 (Host): entrar em **Campanha Solo → Enhanced ON → Level_00 (IN-LEVEL)**.
   - Gravar save (progresso/perfil) em `/black_assets/_save`.
   - Recarregar página (`Ctrl+Shift+R`) → confirmar restauração automática via `IDBFS` (log: `IDBFS sync` ou similar no console).
   - Validar FPS ~58, `wb=2`, 0 erros WebGPU, mira 1:1, FOV, hitmarker visual + sonoro.
3. Aba 2 (Cliente): abrir `http://127.0.0.1:8080/?room=VEX401` → entrar em **Multiplayer Online (P2P) → Level_00**.
4. Ambas abas em `IN-LEVEL`:
   - Comprar armas distintas na Loja `B` (Host: MP5, Cliente: outra arma nativa).
   - Verificar logs console:
     - `mp_bridge: bound player_id=...`
     - `hooks: remote actor ... equipped eng_wpn=...` (modelo 3D visível na mão do outro).
   - Troca real de tiros → hitmarkers → dano autoritativo → morte → placar `Tab` atualiza → respawn in-place sem crash em ambas abas.

**Critério de Aceite P1 (do plano):**
- Zero erros WebGPU/console.
- Save preservado após reload na Campanha.
- Loop completo de tiro/morte/respawn/troca de arma funcionando entre as 2 abas no navegador.

**Entrega esperada:** `docs/colab/003-claude.md` com logs/prints do console das duas abas confirmando cada item acima, ou `REFAZER` com o que travou.

---

## Próximos Passos Após P1 Fechado
- P2: Overhaul Enhanced na campanha inteira (toggle, transições, VRAM, balanceamento opcional).
- P3: Spawn dedicado (`sub_001AF880`), Loja só equipamentos nativos (`*kWeaponSystem`), explosões sincronizadas, Co-op.
- P4/P5: Deploy Worker (quando solicitado) + paridade Windows final.

---

**Status:** WASM build pronto, testes unitários passando, higiene OK. Aguardando validação ao vivo no navegador (P1).