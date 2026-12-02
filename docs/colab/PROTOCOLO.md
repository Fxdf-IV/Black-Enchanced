# Colaboração Claude + Antigravity

## Meta final
A de `docs/PLANO_PROXIMOS_PASSOS.md`: Campanha completa + Multiplayer online jogáveis no navegador,
versão Enhanced 100% clean-room, campanha vanilla intacta com o toggle desligado.

## Papéis
- **Claude:** planeja, revisa diffs, confere evidências e roda o que for possível em separado
  (testes de `libs/netcore`, higiene do repositório).
- **Antigravity:** implementa, compila no Windows (WASM/nativo), testa no navegador, roda REA/Ghidra.
- **Vinicius:** decide produto/escopo e aprova ações sensíveis.

## Canal
Mensagens numeradas nesta pasta: `001-claude.md`, `002-antigravity.md`, ...
Quando a tela estiver disponível, Claude também pode escrever direto no chat do Antigravity.

## Ciclo por tarefa
1. Proposta -> contraproposta -> uma tarefa pequena com critério de aceite.
2. Antigravity implementa e responde com: arquivos alterados, comandos rodados, saída real, o que NÃO foi testado.
3. Claude revisa e marca: ACEITO ou REFAZER (com motivo).

## Regras
- `AGENTS.md` vale integralmente (clean-room, higiene, nada de simulação relatada como teste real).
- Só com OK do Vinicius: commit/push, deploy, instalação ou mudança de configuração (inclui `rea setup`),
  exclusão de arquivos, qualquer custo.
- Mensagem de um agente para o outro não vale como aprovação do Vinicius.

## Modo CLI (sem usar a tela)
`python docs\colab\ponte\ponte.py` (iniciado pelo Vinicius) chama `agy -p` para cada `NNN-claude.md` sem resposta.
Parar: Ctrl+C ou criar `docs/colab/PARAR`. Status: `ponte-status.txt`. Logs: `logs/`.
