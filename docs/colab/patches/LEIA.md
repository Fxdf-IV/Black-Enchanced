# coop-fallback.patch (proposta do Claude, NÃO aplicada e NÃO compilada)

Problema (leitura de código): as duas falhas em `CompleteRemoteActorSpawn` chamam
`EnsureRemoteActorForSlot` mesmo no Co-op, podendo sequestrar um inimigo da missão.

Aplicar somente depois de entregar a validação P1 (`004`), para não misturar builds.
`git apply --check` passou em 02/12/2026. Depois de aplicar: compilar WASM e testar Co-op,
forçando ou observando uma falha de spawn dedicado.

A confirmar: no Co-op, sem fallback, o jogador remoto fica sem corpo se o spawn falhar
(`g_remote_dedicated_failed` não é limpo nesse caminho). Avalie se cabe nova tentativa.
