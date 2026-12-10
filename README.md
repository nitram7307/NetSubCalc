# Calculadora VLSM IPv4

Aplicació de línia d'ordres escrita en Python per calcular l'assignació de subxarxes mitjançant **VLSM** (_Variable Length Subnet Mask_) dins d'una xarxa IPv4 base.

El projecte ha estat desenvolupat com a projecte final de l'assignatura FES per al curs 2026/27.

## Funcionalitats

- Calcula subxarxes de mida diferent segons el nombre d'hosts requerit.
- Ordena les sol·licituds de major a menor bloc per minimitzar la fragmentació.
- Assigna blocs alineats amb els límits de cada subxarxa.
- Accepta dades introduïdes per arguments o de manera interactiva.
- Pot llegir les sol·licituds des d'un fitxer JSON.
- Exporta l'informe en format JSON i CSV.
- Valida la xarxa base, els noms, els nombres d'hosts i l'espai disponible.
- Només treballa amb adreces IPv4.

## Requisits

- Python 3.10 o superior.
- No requereix dependències externes; utilitza la biblioteca estàndard de Python.

Comprova la versió de Python:

```powershell
python --version
```

## Estructura del projecte

```text
main.py          Punt d'entrada del programa.
cli.py           Arguments de la línia d'ordres i interacció amb l'usuari.
models.py        Estructures de dades amb dataclasses.
storage.py       Importació JSON i exportació JSON/CSV.
validators.py    Validació de xarxes i sol·licituds.
vlsm_engine.py   Càlcul i assignació VLSM.
```

## Execució

Des del directori arrel del projecte, utilitza:

```powershell
python main.py
```

Si no indiquis la xarxa base ni les subxarxes, el programa les demanarà de manera interactiva:

```text
Red base CIDR (ej. 192.168.10.0/24): 192.168.10.0/24
Subredes (ej. Aulas:100,LAN:50,WAN:2): Aulas:100,Admin:50,WAN:2
```

### Execució amb arguments

```powershell
python main.py --base 192.168.10.0/24 --subnets "Aulas:100,Admin:50,WAN:2"
```

El format de `--subnets` és `Nom:NombreDeHosts`, amb diverses subxarxes separades per comes.

Per veure totes les opcions disponibles:

```powershell
python main.py --help
```

## Fitxer JSON d'entrada

L'importació JSON es realitza amb `--input-json` i espera aquest format:

```json
{
  "base_network": "192.168.10.0/24",
  "subnets": [
    {
      "name": "Aules",
      "hosts": 100
    },
    {
      "name": "Administracio",
      "hosts": 50
    },
    {
      "name": "WAN",
      "hosts": 2
    }
  ]
}
```

Exemple d'execució:

```powershell
python main.py --input-json exemples/subxarxes.json
```

La clau `base_network` és opcional en el fitxer perquè es pot indicar, també, amb `--base`.

## Exportació d'informes

Es poden exportar els resultats simultàniament en JSON i CSV:

```powershell
python main.py --base 192.168.10.0/24 --subnets "Aulas:100,Admin:50,WAN:2" --out-json informes/resultat.json --out-csv informes/resultat.csv
```

Els resultats inclouen:

- Nom i nombre d'hosts sol·licitats.
- Xarxa i màscara de cada subxarxa.
- Primera i última adreça útil.
- Adreça de broadcast.
- Nombre d'adreces útils i adreces desaprofitades.

## Exemple de sortida

```text
Red base: 192.168.10.0/24 (256 direcciones)
--------------------------------------------------------------------------------------------
Subred          |  Req |  Útiles | Bloque            | Rango útil                 | Broadcast
--------------------------------------------------------------------------------------------
Aulas           |  100 |     126 | 192.168.10.0/25   | 192.168.10.1 - 192.168.10.126 | 192.168.10.127
Admin           |   50 |      62 | 192.168.10.128/26 | 192.168.10.129 - 192.168.10.190 | 192.168.10.191
WAN             |    2 |       2 | 192.168.10.192/30 | 192.168.10.193 - 192.168.10.194 | 192.168.10.195
--------------------------------------------------------------------------------------------
```

## Validacions i comportament

- Els nombres d'hosts han de ser enters positius.
- Els noms de subxarxa no poden estar buits ni repetits.
- Una xarxa CIDR inexacta, com `192.168.10.123/24`, se normalitza a `192.168.10.0/24` i genera un avís.
- Si la xarxa base no té espai suficient, el programa mostra un error de validació i acaba amb el codi `1`.
- Les operacions amb èxit acaben amb el codi `0`.
