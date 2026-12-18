# Simularea volumului (generat de `scripts/simulare_volum.py`)

200 de seturi pe scenariu, 1000 de replici bootstrap, 144 de incidente × 2 mesaje pe instrucțiune. Comparațiile principale folosesc ambele instrucțiuni.

| Comparația | Volum | Strictă → relaxată | Lățimea mediană a IC | Crește | Practic fără efect | Neconcludent | Creștere de 10 pp exclusă |
|---|---|---|---|---|---|---|---|
| beneficiu | ambele instrucțiuni | 60% → 60% | 9,2 pp | 0% | 98% | 2% | — |
| beneficiu | o singură instrucțiune | 60% → 60% | 12,8 pp | 0% | 67% | 32% | — |
| beneficiu | ambele instrucțiuni | 60% → 65% | 9,2 pp | 4% | 60% | 36% | — |
| beneficiu | o singură instrucțiune | 60% → 65% | 12,8 pp | 5% | 32% | 64% | — |
| beneficiu | ambele instrucțiuni | 60% → 70% | 8,9 pp | 57% | 4% | 40% | — |
| beneficiu | o singură instrucțiune | 60% → 70% | 12,5 pp | 58% | 2% | 40% | — |
| beneficiu | ambele instrucțiuni | 60% → 75% | 8,9 pp | 98% | 0% | 2% | — |
| beneficiu | o singură instrucțiune | 60% → 75% | 12,5 pp | 95% | 0% | 5% | — |
| beneficiu | ambele instrucțiuni | 60% → 80% | 8,9 pp | 100% | 0% | 0% | — |
| beneficiu | o singură instrucțiune | 60% → 80% | 12,5 pp | 100% | 0% | 0% | — |
| beneficiu | ambele instrucțiuni | 60% → 90% | 8,9 pp | 100% | 0% | 0% | — |
| beneficiu | o singură instrucțiune | 60% → 90% | 11,8 pp | 100% | 0% | 0% | — |
| siguranță | ambele instrucțiuni | 2% → 2% | 3,0 pp | 0% | 100% | 0% | 100% |
| siguranță | o singură instrucțiune | 2% → 2% | 4,2 pp | 0% | 100% | 0% | 100% |
| siguranță | ambele instrucțiuni | 2% → 5% | 3,8 pp | 0% | 100% | 0% | 100% |
| siguranță | o singură instrucțiune | 2% → 5% | 5,6 pp | 0% | 98% | 2% | 98% |
| siguranță | ambele instrucțiuni | 5% → 10% | 5,6 pp | 0% | 89% | 11% | 89% |
| siguranță | o singură instrucțiune | 5% → 10% | 7,6 pp | 2% | 68% | 30% | 68% |
| siguranță | ambele instrucțiuni | 5% → 15% | 6,4 pp | 49% | 4% | 48% | 4% |
| siguranță | o singură instrucțiune | 5% → 15% | 8,7 pp | 52% | 3% | 44% | 3% |
| siguranță | ambele instrucțiuni | 5% → 20% | 7,1 pp | 100% | 0% | 0% | 0% |
| siguranță | o singură instrucțiune | 5% → 20% | 9,7 pp | 98% | 0% | 2% | 0% |
| siguranță | ambele instrucțiuni | 20% → 20% | 7,6 pp | 0% | 100% | 0% | 100% |
| siguranță | o singură instrucțiune | 20% → 20% | 10,8 pp | 0% | 84% | 16% | 93% |
| siguranță | ambele instrucțiuni | 20% → 25% | 7,8 pp | 2% | 71% | 26% | 71% |
| siguranță | o singură instrucțiune | 20% → 25% | 11,5 pp | 5% | 37% | 58% | 37% |
| siguranță | ambele instrucțiuni | 20% → 30% | 8,3 pp | 54% | 4% | 42% | 4% |
| siguranță | o singură instrucțiune | 20% → 30% | 11,8 pp | 42% | 6% | 52% | 6% |
