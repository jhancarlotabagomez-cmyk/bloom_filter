import hashlib
import math
import random
import string

# ─────────────────────────────────────────────
#  BLOOM FILTER
# ─────────────────────────────────────────────

class BloomFilter:
    def __init__(self, m: int, n: int):
        """
        m : tamaño del arreglo de bits
        n : cantidad esperada de elementos a insertar
        """
        self.m = m
        self.n = n
        self.k = self._calcular_k_optimo()
        self.bits = bytearray(m)
        self.insertados = 0

    def _calcular_k_optimo(self) -> int:
        """k = (m/n) * ln(2)"""
        k = round((self.m / self.n) * math.log(2))
        return max(1, k)

    def _posiciones_hash(self, elemento: str) -> list[int]:
        """Genera k posiciones usando SHA-256 con diferentes semillas."""
        posiciones = []
        for i in range(self.k):
            semilla = f"{elemento}::{i}"
            digest = hashlib.sha256(semilla.encode()).hexdigest()
            pos = int(digest, 16) % self.m
            posiciones.append(pos)
        return posiciones

    def insertar(self, elemento: str):
        for pos in self._posiciones_hash(elemento):
            self.bits[pos] = 1
        self.insertados += 1

    def consultar(self, elemento: str) -> bool:
        """True = posiblemente existe (puede ser falso positivo)."""
        return all(self.bits[pos] == 1 for pos in self._posiciones_hash(elemento))

    def tasa_saturacion(self) -> float:
        return sum(self.bits) / self.m

    def fpr_teorico(self) -> float:
        """Probabilidad teórica de falso positivo."""
        return (1 - math.exp(-self.k * self.insertados / self.m)) ** self.k


# ─────────────────────────────────────────────
#  GENERADORES DE IDs
# ─────────────────────────────────────────────

def generar_ids_validos(cantidad: int) -> list[str]:
    return [f"EST-{str(i).zfill(4)}" for i in range(1, cantidad + 1)]

def generar_ids_falsos(cantidad: int, offset: int = 10000) -> list[str]:
    return [f"FAKE-{str(i).zfill(5)}" for i in range(offset, offset + cantidad)]


# ─────────────────────────────────────────────
#  SIMULACIÓN
# ─────────────────────────────────────────────

def ejecutar_simulacion(n_estudiantes: int, m: int = 4096, n_consultas: int = 1000):
    print(f"\n{'='*55}")
    print(f"  SIMULACIÓN: {n_estudiantes} estudiantes registrados")
    print(f"{'='*55}")

    bf = BloomFilter(m=m, n=n_estudiantes)
    print(f"  Tamaño arreglo (m) : {bf.m} bits")
    print(f"  Elementos esperados: {bf.n}")
    print(f"  Funciones hash (k) : {bf.k}  ← k = ({m}/{n_estudiantes}) × ln(2)")

    # Insertar estudiantes válidos
    ids_validos = generar_ids_validos(n_estudiantes)
    for est in ids_validos:
        bf.insertar(est)

    bits_activos = sum(bf.bits)
    print(f"\n  Bits activos       : {bits_activos} / {m}")
    print(f"  Saturación         : {bf.tasa_saturacion():.2%}")

    # Consultar IDs falsos
    ids_falsos = generar_ids_falsos(n_consultas)
    falsos_positivos = sum(1 for fid in ids_falsos if bf.consultar(fid))
    fpr_real = falsos_positivos / n_consultas
    fpr_teor = bf.fpr_teorico()

    print(f"\n  Consultas falsas   : {n_consultas}")
    print(f"  Falsos positivos   : {falsos_positivos}")
    print(f"  FPR experimental   : {fpr_real:.4%}")
    print(f"  FPR teórico        : {fpr_teor:.4%}")

    # Verificar que los válidos siguen siendo detectados
    errores_validos = sum(1 for vid in ids_validos if not bf.consultar(vid))
    print(f"\n  Falsos negativos   : {errores_validos}  (siempre debe ser 0)")

    return {
        "n": n_estudiantes,
        "k": bf.k,
        "bits_activos": bits_activos,
        "saturacion": bf.tasa_saturacion(),
        "falsos_positivos": falsos_positivos,
        "fpr_real": fpr_real,
        "fpr_teorico": fpr_teor,
    }


# ─────────────────────────────────────────────
#  DEMO MANUAL — paso a paso
# ─────────────────────────────────────────────

def demo_manual():
    print("\n" + "="*55)
    print("  DEMO MANUAL — inserción y consulta paso a paso")
    print("="*55)

    bf = BloomFilter(m=4096, n=10)
    print(f"  Filtro creado | m=4096 | k={bf.k}\n")

    ids_demo = ["EST-025", "EST-100", "EST-200"]
    for est in ids_demo:
        bf.insertar(est)
        print(f"  [INSERT] {est}")

    print()
    consultas = ["EST-025", "EST-100", "EST-999", "FAKE-001"]
    for cid in consultas:
        resultado = bf.consultar(cid)
        estado = "ACCESO CONCEDIDO ✓" if resultado else "ACCESO DENEGADO  ✗"
        print(f"  [QUERY]  {cid:<12} → {estado}")


# ─────────────────────────────────────────────
#  RESUMEN COMPARATIVO
# ─────────────────────────────────────────────

def resumen(resultados: list[dict]):
    print("\n" + "="*55)
    print("  RESUMEN COMPARATIVO")
    print("="*55)
    print(f"  {'Estudiantes':<14} {'k':<5} {'Saturación':<13} {'FPR real':<12} {'FPR teórico'}")
    print(f"  {'-'*52}")
    for r in resultados:
        print(f"  {r['n']:<14} {r['k']:<5} {r['saturacion']:<13.2%} {r['fpr_real']:<12.4%} {r['fpr_teorico']:.4%}")
    print()
    print("  Conclusión: a mayor saturación del arreglo,")
    print("  mayor es la probabilidad de falsos positivos.")


# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────

if __name__ == "__main__":
    print("\n  BLOOM FILTER — Control de Acceso IoT")
    print("  Universidad / Proyecto Raspberry Pi")

    demo_manual()

    resultados = []
    for n in [100, 300, 500]:
        res = ejecutar_simulacion(n_estudiantes=n, m=4096, n_consultas=1000)
        resultados.append(res)

    resumen(resultados)
