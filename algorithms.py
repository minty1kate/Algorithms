from collections import deque


def brute_force(text, pattern):
    """Брутфорс"""
    n = len(text)
    m = len(pattern)
    if m == 0 or m > n:
        return []

    result = []
    for i in range(n - m + 1):
        match = True
        for j in range(m):
            if text[i + j] != pattern[j]:
                match = False
                break
        if match:
            result.append(i)
    return result


def knuth_morris_pratt(text, pattern):
    """Кнут-Моррис-Пратт"""
    n = len(text)
    m = len(pattern)
    if m == 0 or m > n:
        return []

    lps = [0] * m
    length = 0
    i = 1
    while i < m:
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        elif length != 0:
            length = lps[length - 1]
        else:
            lps[i] = 0
            i += 1

    result = []
    i = 0
    j = 0
    while i < n:
        if pattern[j] == text[i]:
            i += 1
            j += 1

        if j == m:
            result.append(i - j)
            j = lps[j - 1]
        elif i < n and pattern[j] != text[i]:
            if j != 0:
                j = lps[j - 1]
            else:
                i += 1

    return result


def rabin_karp_poly(text, pattern):
    """Рабин-Карп (полиномиальный кольцевой хеш)"""
    n = len(text)
    m = len(pattern)
    if m == 0 or m > n:
        return []

    base = 257
    mod = 1000000007
    h = 1
    for _ in range(m - 1):
        h = (h * base) % mod

    p_hash = 0
    t_hash = 0
    for i in range(m):
        p_hash = (base * p_hash + ord(pattern[i])) % mod
        t_hash = (base * t_hash + ord(text[i])) % mod

    result = []
    for i in range(n - m + 1):
        if p_hash == t_hash:
            if text[i : i + m] == pattern:
                result.append(i)
        if i < n - m:
            t_hash = (base * (t_hash - ord(text[i]) * h) + ord(text[i + m])) % mod

    return result


def rabin_karp_sum(text, pattern):
    """Рабин-Карп (модификация: простой аддитивный хеш)"""
    n = len(text)
    m = len(pattern)
    if m == 0 or m > n:
        return []

    p_hash = 0
    t_hash = 0
    for i in range(m):
        p_hash += ord(pattern[i])
        t_hash += ord(text[i])

    result = []
    for i in range(n - m + 1):
        if p_hash == t_hash:
            if text[i : i + m] == pattern:
                result.append(i)
        if i < n - m:
            t_hash = t_hash - ord(text[i]) + ord(text[i + m])

    return result


class AhoCorasickAutomaton:
    """Конечный автомат Ахо-Корасик"""

    def __init__(self, patterns):
        self.goto = [{}]
        self.fail = [0]
        self.output = [[]]

        for pat in patterns:
            if not pat:
                continue
            state = 0
            for ch in pat:
                if ch not in self.goto[state]:
                    self.goto[state][ch] = len(self.goto)
                    self.goto.append({})
                    self.fail.append(0)
                    self.output.append([])
                state = self.goto[state][ch]
            self.output[state].append(len(pat))

        queue = deque()
        for next_state in self.goto[0].values():
            queue.append(next_state)

        while queue:
            r = queue.popleft()
            for ch, u in self.goto[r].items():
                queue.append(u)
                state = self.fail[r]
                while state != 0 and ch not in self.goto[state]:
                    state = self.fail[state]
                self.fail[u] = self.goto[state].get(ch, 0)
                self.output[u].extend(self.output[self.fail[u]])

    def search(self, text):
        state = 0
        result = []
        for i, ch in enumerate(text):
            while state != 0 and ch not in self.goto[state]:
                state = self.fail[state]
            state = self.goto[state].get(ch, 0)
            for pat_len in self.output[state]:
                result.append(i - pat_len + 1)
        return result


def aho_corasick(text, pattern):
    """Ахо-Корасик [конечный автомат]"""
    if not pattern or len(pattern) > len(text):
        return []
    automaton = AhoCorasickAutomaton([pattern])
    return automaton.search(text)


# ВАРИАТИВНАЯ ЧАСТЬ

def boyer_moore_horspool(text, pattern):
    """Бойер-Мур-Хорспул"""
    n = len(text)
    m = len(pattern)
    if m == 0 or m > n:
        return []

    shift = {}
    for i in range(m - 1):
        shift[pattern[i]] = m - 1 - i

    result = []
    i = 0
    while i <= n - m:
        j = m - 1
        while j >= 0 and pattern[j] == text[i + j]:
            j -= 1
        if j < 0:
            result.append(i)
            i += 1
        else:
            i += shift.get(text[i + m - 1], m)

    return result


def z_function(text, pattern):
    """Z-функция"""
    n = len(text)
    m = len(pattern)
    if m == 0 or m > n:
        return []

    concat = pattern + "\0" + text
    total_len = len(concat)
    z = [0] * total_len
    left = 0
    right = 0

    for i in range(1, total_len):
        if i <= right:
            z[i] = min(right - i + 1, z[i - left])
        while z[i] < m and i + z[i] < total_len and concat[z[i]] == concat[i + z[i]]:
            z[i] += 1
        if i + z[i] - 1 > right:
            left = i
            right = i + z[i] - 1

    result = []
    for i in range(m + 1, total_len):
        if z[i] == m:
            result.append(i - m - 1)

    return result

def suffix_array_search(text, pattern):
    """Суффиксный массив"""
    n = len(text)
    m = len(pattern)
    if m == 0 or m > n:
        return []

    limit = max(m, 1000)

    def get_suffix(idx):
        return text[idx: idx + limit]

    sa = list(range(n))
    sa.sort(key=get_suffix)

    left = 0
    right = n
    while left < right:
        mid = (left + right) // 2
        if text[sa[mid]: sa[mid] + m] < pattern:
            left = mid + 1
        else:
            right = mid
    start = left

    left = start
    right = n
    while left < right:
        mid = (left + right) // 2
        if text[sa[mid]: sa[mid] + m] <= pattern:
            left = mid + 1
        else:
            right = mid
    end = left

    result = []
    for i in range(start, end):
        result.append(sa[i])
    result.sort()
    return result