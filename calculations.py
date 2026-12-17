"""Calculs d'arithmétique utilisés par Modulo.

Les fonctions du début font les calculs. Les fonctions calcul_* préparent
les résultats et les étapes affichés par le site. Les clés des dictionnaires
(g, value, rows...) restent identiques car le JavaScript les utilise.
"""
from math import gcd, isqrt
import re


def integer(value, label="Nombre"):
    if not isinstance(value, (str, int)) or isinstance(value, bool):
        raise ValueError(f"{label} : saisissez un entier.")
    text = str(value).strip()
    if len(text) > 100 or not re.fullmatch(r"[+-]?[0-9]+", text):
        raise ValueError(f"{label} : entier requis, limité à 100 caractères.")
    return int(text)


def extended_gcd(a, b):
    """Calculer le PGCD et les coefficients de Bézout, en gardant les étapes."""
    reste = abs(a)
    reste_suivant = abs(b)
    signe_a = 1
    signe_b = 1
    if a < 0:
        signe_a = -1
    if b < 0:
        signe_b = -1

    # Chaque reste s'écrit comme une combinaison de |a| et |b|.
    x = 1
    y = 0
    x_suivant = 0
    y_suivant = 1
    divisions = []
    coefficients = [[reste, signe_a, 0], [reste_suivant, 0, signe_b]]

    while reste_suivant != 0:
        quotient = reste // reste_suivant
        nouveau_reste = reste % reste_suivant
        nouveau_x = x - quotient * x_suivant
        nouveau_y = y - quotient * y_suivant

        divisions.append({"a": reste, "b": reste_suivant,
                          "q": quotient, "r": nouveau_reste})

        reste = reste_suivant
        reste_suivant = nouveau_reste
        x = x_suivant
        x_suivant = nouveau_x
        y = y_suivant
        y_suivant = nouveau_y
        if reste_suivant != 0:
            coefficients.append([reste_suivant, x_suivant * signe_a,
                                 y_suivant * signe_b])

    return {"g": reste, "x": x * signe_a, "y": y * signe_b,
            "rows": divisions, "coefficients": coefficients}


def inverse(a, n):
    """Un inverse existe si le PGCD de a et n vaut 1."""
    if n < 2:
        raise ValueError("Le module doit être supérieur ou égal à 2.")
    resultat = extended_gcd(a, n)
    if resultat["g"] == 1:
        resultat["value"] = resultat["x"] % n
    else:
        resultat["value"] = None
    return resultat


def factors(n):
    """Décomposer n en facteurs premiers : [facteur, exposant]."""
    if not 1 <= n <= 10**12:
        raise ValueError("Choisissez n entre 1 et 1 000 000 000 000.")
    facteurs = []
    diviseur = 2
    while diviseur * diviseur <= n:
        exposant = 0
        while n % diviseur == 0:
            n = n // diviseur
            exposant = exposant + 1
        if exposant > 0:
            facteurs.append([diviseur, exposant])
        # Après 2, seuls les diviseurs impairs sont nécessaires.
        if diviseur == 2:
            diviseur = 3
        else:
            diviseur = diviseur + 2
    if n > 1:
        facteurs.append([n, 1])
    return facteurs


def totient(n):
    """Appliquer la formule d'Euler avec les facteurs premiers distincts."""
    resultat = n
    for facteur, exposant in factors(n):
        resultat = resultat // facteur * (facteur - 1)
    return resultat


def is_prime(n):
    """Tester les diviseurs jusqu'à la racine carrée de n."""
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    for diviseur in range(3, isqrt(n) + 1, 2):
        if n % diviseur == 0:
            return False
    return True


def rsa_keys(p, q, e):
    """Vérifier p, q et e, puis calculer le module n et l'exposant privé d."""
    if not (2 <= p <= 10**6 and 2 <= q <= 10**6) or not is_prime(p) or not is_prime(q):
        raise ValueError("p et q doivent être premiers, entre 2 et 1 000 000.")
    if p == q:
        raise ValueError("Choisissez deux nombres premiers distincts.")
    n = p * q
    phi = (p - 1) * (q - 1)
    if not 1 < e < phi:
        raise ValueError("Il faut 1 < e < φ(n).")
    d = inverse(e, phi)["value"]
    if d is None:
        raise ValueError("e et φ(n) doivent être premiers entre eux.")
    return {"p": p, "q": q, "e": e, "n": n, "t": phi, "d": d}


def read_number(data, key):
    """Lire un entier envoyé par le formulaire."""
    return integer(data.get(key, ""), key)


def calculate(operation, data):
    """Choisir le calcul demandé par le site."""
    if operation == "inverse":
        return calcul_inverse(data)
    if operation == "congruences":
        return calcul_congruences(data)
    if operation == "fermat":
        return calcul_fermat(data)
    if operation == "diffie-hellman":
        return calcul_diffie_hellman(data)
    if operation in ("euclide", "ppcm"):
        return calcul_euclide(data, operation)
    if operation == "euler":
        return calcul_euler(data)
    if operation in ("rsa", "crypt"):
        return calcul_rsa(data, operation)
    raise ValueError("Module inconnu.")


def calcul_inverse(data):
    a = read_number(data, 'a')
    n = read_number(data, 'n')
    result = inverse(a, n)
    value = result["value"]
    result["a"] = a
    result["n"] = n
    result["last"] = n - 1
    result["product"] = None
    if value is not None:
        result["product"] = a * value
    if value is not None and n <= 10**12:
        result.update(phi=totient(n), prime=is_prime(n))
        result["exponent"] = result["phi"]-1
    return result


def calcul_congruences(data):
    """Calculer un reste, résoudre une équation ou comparer deux restes."""
    mode = data.get("mode", "check")
    a = read_number(data, 'a')
    n = read_number(data, 'n')
    if n < 2:
        raise ValueError("Le module doit être supérieur ou égal à 2.")
    if mode == "remainder":
        return dict(mode=mode, a=a, n=n, q=a//n, r=a%n)
    b = read_number(data, "b")
    if mode == "solve":
        g = gcd(a, n)
        result = {"mode": mode, "a": a, "b": b, "n": n,
                  "g": g, "solvable": b % g == 0}
        # ax = b modulo n admet une solution si le PGCD divise b.
        if b % g != 0:
            return result
        reduced_a = a // g
        reduced_b = b // g
        modulus = n // g
        if modulus > 1:
            u = inverse(reduced_a, modulus)['value']
        else:
            u = 0
        x = (reduced_b * u) % modulus
        result.update(
            reduced_a=reduced_a, reduced_b=reduced_b, modulus=modulus,
            u=u, x=x, product=a * x,
        )
        return result
    if mode != "check":
        raise ValueError("Choisissez un mode de congruence valide.")
    difference = a - b
    return {
        "mode": mode, "a": a, "b": b, "n": n,
        "ra": a % n, "rb": b % n, "qa": a // n, "qb": b // n,
        "difference": difference, "quotient": difference // n,
        "remainder": difference % n, "congruent": difference % n == 0,
    }


def calcul_fermat(data):
    """Réduire l'exposant si possible, puis détailler les carrés successifs."""
    a = read_number(data, 'a')
    n = read_number(data, 'n')
    simple = str(data.get("exponent", "")).strip() == ""
    if simple:
        exponent = 1
    else:
        exponent = read_number(data, 'exponent')
    if simple:
        if n < 2:
            raise ValueError("Le module doit être supérieur ou égal à 2.")
        return dict(simple=True,a=a,n=n,q=a//n,r=a%n)
    if not 2 <= n <= 10**6 or not 0 <= exponent <= 10**12:
        raise ValueError("Choisissez 2 ≤ n ≤ 1 000 000 et 0 ≤ l’exposant ≤ 10¹².")
    g = gcd(a, n)
    prime = is_prime(n)
    period = None
    if g == 1:
        if prime:
            period = n - 1
        else:
            period = totient(n)
    if period:
        reduced = exponent % period
    else:
        reduced = exponent
    rows = []
    power = 1
    residue = a % n
    accumulator = 1
    while power <= reduced:
        # Déterminer si cette puissance de 2 apparaît dans l'exposant.
        used = (reduced // power) % 2 == 1
        if used:
            accumulator = accumulator * residue % n
        rows.append(dict(power=power, residue=residue, used=used, accumulator=accumulator))
        power *= 2
        residue = residue * residue % n
    quotient = None
    if period:
        quotient = exponent // period
    return {
        "a": a, "exponent": exponent, "n": n,
        "g": g, "prime": prime, "period": period,
        "reduced": reduced, "quotient": quotient,
        "rows": rows, "value": pow(a, exponent, n),
    }


def calcul_euclide(data, operation):
    a = read_number(data, 'a')
    b = read_number(data, 'b')
    if a == b == 0 and operation == "euclide":
        raise ValueError("Choisissez au moins un entier non nul.")
    result = extended_gcd(a, b)
    result["a"] = a
    result["b"] = b
    if result["g"] == 0:
        result["lcm"] = 0
    else:
        result["lcm"] = abs(a * b) // result["g"]
    if b == 0:
        result['division'] = None
    else:
        result['division'] = dict(q=(a - a % abs(b)) // b, r=a % abs(b))
    return result


def primitive_root_checks(g, p):
    """Pour p premier, tester g avec chaque facteur premier de p - 1."""
    checks = []
    for facteur, exposant in factors(p - 1):
        puissance = (p - 1) // facteur
        reste = pow(g, puissance, p)
        checks.append(dict(factor=facteur, exponent=puissance, residue=reste))
    return checks


def calcul_diffie_hellman(data):
    """Simuler les deux participants à l'échange de clés du cours."""
    p = read_number(data, "p")
    g = read_number(data, "g")
    a = read_number(data, "a")
    b = read_number(data, "b")
    if not 5 <= p <= 10**6 or not is_prime(p):
        raise ValueError("p doit être premier, entre 5 et 1 000 000.")
    if not 2 <= g < p:
        raise ValueError("Choisissez g entre 2 et p − 1.")
    checks = primitive_root_checks(g, p)
    for check in checks:
        if check["residue"] == 1:
            raise ValueError("g n’est pas une racine primitive modulo p. Essayez p = 23 et g = 5.")
    if not (1 <= a <= p - 2 and 1 <= b <= p - 2):
        raise ValueError("Les secrets a et b doivent être compris entre 1 et p − 2.")

    # Alice et Bob ne transmettent que ces deux valeurs publiques.
    A = pow(g, a, p)
    B = pow(g, b, p)
    # Chacun utilise la valeur reçue et son propre exposant secret.
    key_alice = pow(B, a, p)
    key_bob = pow(A, b, p)
    return dict(p=p, g=g, a=a, b=b, A=A, B=B,
                K=key_alice, key_bob=key_bob, product=a * b, checks=checks)


def calcul_euler(data):
    n = read_number(data, "n")
    fs = factors(n)
    residues = []
    if n <= 100:
        for k in range(1, n + 1):
            residues.append({"k": k, "coprime": gcd(k, n) == 1})
    return dict(n=n, factors=fs, phi=totient(n), residues=residues)


def calcul_rsa(data, operation):
    """Chiffrer avec e ou déchiffrer avec d, bloc par bloc."""
    p = read_number(data, "p")
    q = read_number(data, "q")
    e = read_number(data, "e")
    key = rsa_keys(p, q, e)
    if operation == "rsa":
        return key
    mode = data.get('mode')
    action = data.get('action')
    message = data.get('message')
    if mode not in ("text", "number") or action not in ("encrypt", "decrypt"):
        raise ValueError("Mode ou opération RSA invalide.")
    if not isinstance(message, str) or not message.strip():
        raise ValueError("Saisissez un message ou un nombre.")
    if action == "encrypt":
        if mode == "text":
            if key["n"] <= 255:
                raise ValueError("Pour le texte UTF-8, n doit être supérieur à 255 (essayez 61 et 53).")
            if len(message) > 500:
                raise ValueError("Limitez le message à 500 caractères.")
            blocks = list(message.encode("utf-8"))
        else:
            blocks = [integer(message, "Message")]
        exponent = key["e"]
    else:
        parts = re.split(r"[\s,;]+", message.strip())
        if len(parts) > 2000 or (mode == "number" and len(parts) != 1):
            raise ValueError("Un bloc en mode Nombre ; au maximum 2 000 blocs en mode Texte.")
        blocks = []
        for part in parts:
            blocks.append(integer(part, "Bloc chiffré"))
        exponent = key["d"]
    for block in blocks:
        if not 0 <= block < key["n"]:
            raise ValueError(f"Chaque bloc doit être compris entre 0 et {key['n']-1}.")
    # pow(bloc, exposant, module) calcule directement la puissance modulo n.
    output = []
    for block in blocks:
        result_block = pow(block, exponent, key["n"])
        output.append(result_block)
    decoded = None
    if action == "decrypt":
        if mode == "text":
            try:
                decoded = bytes(output).decode("utf-8")
            except (ValueError, UnicodeDecodeError):
                raise ValueError("Le résultat n’est pas un texte UTF-8 valide. Vérifiez les clés et les blocs.") from None
        else:
            decoded = str(output[0])
    return dict(key=key, input=blocks, output=output, decoded=decoded, mode=mode, action=action, exponent=exponent)




def json_safe(value):
    """Éviter toute perte de précision dans le navigateur : nombres en chaînes."""
    if isinstance(value, bool) or value is None:
        return value
    if isinstance(value, int):
        return str(value)
    if isinstance(value, dict):
        return {k:json_safe(v) for k,v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(v) for v in value]
    return value
