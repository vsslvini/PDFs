# Validação do estado do perfil eSIM via adb

Guia para confirmar se um perfil eSIM está **habilitado** ou **desabilitado** usando apenas `adb`, sem abrir as Configurações do aparelho.

> **Observação:** nomes de campos e formato das saídas do `dumpsys` mudam entre versões do Android e entre fabricantes (a Samsung, por exemplo, tem customizações próprias). Use os comandos abaixo como ponto de partida e ajuste os `grep` conforme o que o seu build imprimir.

---

## 1. Conceitos rápidos

| Conceito | O que é |
|---|---|
| **eUICC** | O chip físico soldado que armazena perfis eSIM. |
| **Perfil** | Uma "linha" de operadora instalada no eUICC, identificada pelo **ICCID**. |
| **Slot** | Posição lógica de cartão vista pelo framework (SIM físico e eUICC ocupam slots diferentes). |
| **Porta (port)** | A partir do Android 13, com MEP (Multiple Enabled Profiles), um eUICC pode ter mais de uma porta, cada uma com um perfil habilitado. |
| **Subscription** | A representação do perfil no framework (`SubscriptionInfo`), com um `subId`. |

Um perfil **habilitado** aparece em três lugares ao mesmo tempo:

1. No eUICC, com `profileState = 1` (tag ASN.1 `9F70` do SGP.22).
2. No framework, como subscription embarcada (`isEmbedded = true`) associada a um slot válido.
3. Na rede, como um telefone (phone) com estado de registro próprio.

Um perfil **desabilitado** continua instalado (aparece na lista de subscriptions embarcadas), mas sem slot ativo e sem estado de serviço.

---

## 2. Pré-requisitos

```bash
adb devices                 # confirma que o aparelho está conectado e autorizado
adb shell getprop ro.build.version.release   # versão do Android
adb shell getprop ro.build.type              # user, userdebug ou eng
```

- Em build **user**, alguns comandos podem retornar erro de permissão ou mascarar o ICCID nos logs (proteção de dado sensível).
- Em build **userdebug/eng**, a saída costuma vir completa.

---

## 3. Passo 1: identificar qual slot é o eUICC

```bash
adb shell dumpsys phone | grep -iE "UiccSlot|isEuicc|mCardState|mIsEuicc|UiccPort|mPortIdx"
```

O que procurar:

- Um bloco de `UiccSlot` com `isEuicc=true` (ou `mIsEuicc=true`). Esse é o slot do eSIM.
- Dentro dele, um ou mais `UiccPort`, cada um com seu índice de porta.
- `mCardState=CARDSTATE_PRESENT` indica que o eUICC está presente e respondendo.

Se quiser ver o bloco inteiro do `UiccController` para ler com calma:

```bash
adb shell dumpsys phone > dumpsys_phone.txt
```

E depois procure por `UiccController` no arquivo.

---

## 4. Passo 2: listar as subscriptions e ver quais estão ativas

### Android 14 ou superior

```bash
adb shell dumpsys isub
```

O serviço `isub` é o `SubscriptionManagerService`. Procure, para cada subscription:

| Campo | Perfil habilitado | Perfil desabilitado |
|---|---|---|
| `isEmbedded` | `true` | `true` |
| `simSlotIndex` | índice válido (`0`, `1`...) | `-1` |
| `portIndex` | índice da porta em uso | irrelevante / `-1` |
| presença na lista de ativas | sim | não |

Filtro útil:

```bash
adb shell dumpsys isub | grep -iE "subId|iccId|isEmbedded|simSlotIndex|portIndex|carrierName|active"
```

### Android 13 ou inferior

O serviço se chama de outro jeito e o formato é diferente, mas as mesmas informações aparecem no dump do `phone`:

```bash
adb shell dumpsys phone | grep -iE "SubscriptionInfo|isEmbedded|mSimSlotIndex|mPortIndex"
```

---

## 5. Passo 3: consultar a base de subscriptions diretamente

A tabela `siminfo` do TelephonyProvider guarda todas as subscriptions conhecidas pelo aparelho:

```bash
adb shell content query \
  --uri content://telephony/siminfo \
  --projection _id:icc_id:display_name:is_embedded:sim_id:port_index
```

Como interpretar:

- `is_embedded=1`: é um perfil eSIM.
- `sim_id` é o índice do slot. **`sim_id=-1` significa que o perfil não está ativo** em nenhum slot.
- `sim_id` com valor válido (`0`, `1`...) significa que o perfil está habilitado naquele slot.

> Em build user esse comando pode falhar com `SecurityException`. Nesse caso, use os passos 2 e 4.

---

## 6. Passo 4: confirmar pelo lado da rede

Um perfil habilitado gera um telefone (phone) com estado de serviço próprio:

```bash
adb shell dumpsys telephony.registry | grep -iE "mPhoneId|mSubId|mServiceState|mDataConnectionState|voiceRegState|dataRegState"
```

- Se o `subId` do perfil eSIM aparece com `voiceRegState`/`dataRegState` em `IN_SERVICE` (ou `0`), ele está habilitado e registrado.
- Se o `subId` não aparece, o perfil não está ativo.

Propriedades complementares (uma entrada por slot, separadas por vírgula):

```bash
adb shell getprop gsm.sim.state          # ex.: LOADED,ABSENT
adb shell getprop gsm.sim.operator.alpha # nome da operadora por slot
adb shell getprop gsm.operator.alpha     # operadora da rede registrada
```

> Essas propriedades **não** diferenciam SIM físico de eSIM. Cruze a posição (slot) com o que você descobriu no passo 1.

---

## 7. Passo 5: estado do EuiccController

```bash
adb shell dumpsys econtroller
```

Mostra o estado do `EuiccController` e do `EuiccConnector` (a ponte entre o framework e o app LPA). Útil para ver:

- se o LPA está vinculado (bound) e respondendo;
- operações recentes (download, enable, disable, switch).

---

## 8. Passo 6: acompanhar ao vivo pelo logcat

Para ver a transição acontecendo (por exemplo, quando outra pessoa ou um teste automatizado habilita ou desabilita o perfil):

```bash
adb logcat -c    # limpa o buffer antes
adb logcat -b main -b radio -v time \
  -s EuiccController EuiccConnector UiccController UiccSlot UiccPort UiccProfile SubscriptionManagerService RILJ
```

Em Android 13 ou inferior, troque `SubscriptionManagerService` por `SubscriptionController`.

Sinais típicos de um perfil sendo habilitado:

1. `EuiccController`/`EuiccConnector` registram a operação de switch.
2. `UiccSlot`/`UiccPort` mostram a mudança de ICCID na porta.
3. `UiccProfile` carrega os registros do novo perfil.
4. `SubscriptionManagerService` atualiza a subscription com um slot válido.
5. `RILJ` mostra as requisições ao modem (status do SIM, registro na rede).

Para salvar em arquivo e analisar depois:

```bash
adb logcat -b all -v time > log_esim.txt
```

---

## 9. Nível eUICC: a tag ASN.1 do estado do perfil

Pela especificação GSMA SGP.22, o estado real do perfil fica dentro do chip:

| Tag | Significado |
|---|---|
| `BF2D` | `GetProfilesInfo` (comando e resposta) |
| `E3` | `ProfileInfo` (um por perfil) |
| `5A` | ICCID do perfil |
| `9F70` | `profileState`: `0` = desabilitado, `1` = habilitado |
| `BF31` | `EnableProfile` |
| `BF32` | `DisableProfile` |

Enviar esse APDU manualmente exige privilégio (carrier privilege ou acesso de sistema), por isso na prática a validação via adb é feita pelos passos anteriores, que refletem o que o LPA leu do chip. Se o seu build tiver logs detalhados do LPA ou do RIL, procure `BF2D` ou `9F70` no logcat.

---

## 10. Script para automatizar a verificação

Salve como `check_esim.sh`:

```bash
#!/usr/bin/env bash
# Verificação rápida do estado dos perfis eSIM via adb

echo "=== Build ==="
adb shell getprop ro.build.version.release
adb shell getprop ro.build.type
echo

echo "=== Slots / eUICC ==="
adb shell dumpsys phone | grep -iE "UiccSlot|isEuicc|mCardState|UiccPort"
echo

echo "=== Subscriptions (isub, Android 14+) ==="
adb shell dumpsys isub 2>/dev/null \
  | grep -iE "subId|iccId|isEmbedded|simSlotIndex|portIndex|carrierName"
echo

echo "=== siminfo (pode falhar em build user) ==="
adb shell content query \
  --uri content://telephony/siminfo \
  --projection _id:icc_id:display_name:is_embedded:sim_id:port_index 2>&1
echo

echo "=== Estado de rede ==="
adb shell dumpsys telephony.registry \
  | grep -iE "mPhoneId|mSubId|voiceRegState|dataRegState" | head -n 40
echo

echo "=== Propriedades ==="
echo "gsm.sim.state          = $(adb shell getprop gsm.sim.state)"
echo "gsm.sim.operator.alpha = $(adb shell getprop gsm.sim.operator.alpha)"
```

Execução:

```bash
chmod +x check_esim.sh
./check_esim.sh
```

---

## 11. Checklist de decisão

O perfil eSIM está **habilitado** se:

- [ ] o slot eUICC está presente (`isEuicc=true`, `CARDSTATE_PRESENT`);
- [ ] a subscription tem `isEmbedded=true` e `simSlotIndex`/`sim_id` diferente de `-1`;
- [ ] o ICCID do perfil aparece numa porta ativa do eUICC;
- [ ] o `subId` aparece no `telephony.registry` com estado de serviço.

O perfil está **instalado mas desabilitado** se:

- [ ] a subscription existe com `isEmbedded=true`;
- [ ] mas `simSlotIndex`/`sim_id` é `-1`;
- [ ] e o `subId` não tem estado de serviço no `telephony.registry`.

Se nem a subscription embarcada aparece, o perfil **não está instalado** (ou o LPA ainda não sincronizou a lista; nesse caso confira o passo 5).

---

## 12. Problemas comuns

| Sintoma | Causa provável | O que fazer |
|---|---|---|
| `SecurityException` no `content query` | build user sem permissão para o shell | usar `dumpsys isub` e `dumpsys phone` |
| ICCID aparece mascarado | proteção de dado sensível em build user | comparar pelo `subId` ou `carrierName` |
| `dumpsys isub` não existe | Android 13 ou inferior | usar `dumpsys phone` |
| perfil habilitado mas sem serviço | problema de registro na rede, não no perfil | olhar `RILJ` e `ServiceStateTracker` no logcat |
| `econtroller` sem LPA vinculado | app LPA desabilitado ou travado | verificar o pacote do LPA com `adb shell pm list packages \| grep -i euicc` |
