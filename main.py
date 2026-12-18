import os
import sys

sys.set_int_max_str_digits(1000000)

# Map maze bytes to binary digits: wall/newline -> 0, open/S/E -> 1.
TAB = bytes.maketrans(b"#\n.SE", b"00111")
EXP = None  # lazy byte-expansion table for bitset -> grid conversion


def cell_bfs(g, w, frontier, epos, dist, openv, mark):
    """Level-by-level BFS on a byte grid with stride w.

    Cells equal to openv are unvisited open cells; visited cells are
    overwritten with mark.  The exit cell starts as openv, so it has
    been reached exactly when it turns into mark after a level.
    The grid must have a non-open border (padding rows and the
    newline column) so neighbour indices never wrap or leave range.
    """
    while frontier:
        nxt = []
        ap = nxt.append
        for p in frontier:
            n = p - 1
            if g[n] == openv:
                g[n] = mark
                ap(n)
            n = p + 1
            if g[n] == openv:
                g[n] = mark
                ap(n)
            n = p - w
            if g[n] == openv:
                g[n] = mark
                ap(n)
            n = p + w
            if g[n] == openv:
                g[n] = mark
                ap(n)
        dist += 1
        if g[epos] == mark:
            return dist
        frontier = nxt
    return -1


def direct_cell(chunk, w, s, e):
    g = bytearray(w + len(chunk) + w + 1)
    g[w:w + len(chunk)] = chunk
    g[w + e] = 46  # E counts as an open cell
    return cell_bfs(g, w, [w + s], w + e, 0, 46, 35)


def solve(chunk):
    c = chunk.find(b"\n")
    if c < 0:
        c = len(chunk)
    w = c + 1
    s = chunk.find(b"S")
    e = chunk.find(b"E")
    rows = (len(chunk) + 1) // w
    if rows == 1 or c == 1:
        lo, hi = (s, e) if s < e else (e, s)
        if chunk.count(b"#", lo, hi):
            return -1
        return (hi - lo) // w if c == 1 else hi - lo
    length = len(chunk)
    if rows <= 2 or c <= 2:
        return direct_cell(chunk, w, s, e)
    if length > 4000:
        # Estimate the wall share from three windows.  Corridor mazes
        # (perfect/looped, about half walls) have a tiny BFS frontier,
        # so a plain cell BFS beats bit-parallel levels there.
        if length > 24000:
            win = 8192
            mid = length // 2
            walls = (chunk.count(b"#", 0, win)
                     + chunk.count(b"#", mid, mid + win)
                     + chunk.count(b"#", length - win, length))
            sampled = 3 * win
        else:
            walls = chunk.count(b"#")
            sampled = length
        if walls * 100 > 44 * sampled:
            return direct_cell(chunk, w, s, e)

    # Bit-parallel BFS: one bit per cell, stride w (the newline column
    # is a permanent 0 bit, so left/right shifts cannot wrap rows).
    t = chunk.translate(TAB)
    flipped = e < length - 1 - e
    if flipped:
        # Put E at a low bit position so the per-level test against
        # its single-bit mask scans as few digits as possible.
        t = t[::-1]
        s = length - 1 - s
        e = length - 1 - e
    frontier = 1 << (length - 1 - s)
    ebit = 1 << (length - 1 - e)
    open_mask = int(t, 2)
    avail = open_mask ^ frontier  # open cells not yet reached
    dist = 0
    thresh = length // 2000
    if thresh < 4:
        thresh = 4
    next_check = 16
    while True:
        frontier = ((frontier << 1) | (frontier >> 1)
                    | (frontier << w) | (frontier >> w)) & avail
        if not frontier:
            return -1
        dist += 1
        if frontier & ebit:
            return dist
        avail ^= frontier
        if dist == next_check:
            next_check += next_check // 2
            pc = frontier.bit_count()
            # Sparse frontier (corridors): bit-parallel levels now
            # cost more than visiting cells one by one, so finish
            # with cell BFS from the current frontier.  The pc*6
            # test keeps random mazes, whose frontier grows roughly
            # in proportion to dist, on the bit-parallel path.
            if pc < thresh and pc * 6 < dist:
                # Frontier cell indices in the (possibly flipped)
                # mask layout, extracted from its binary string:
                # clearing set bits one by one would each cost a
                # big-int operation over the whole mask.
                bits = bin(frontier)
                off = length - len(bits)
                fl = []
                i = bits.find("1")
                while i >= 0:
                    fl.append(off + i)
                    i = bits.find("1", i + 1)
                reached = open_mask ^ avail
                if reached.bit_count() * 25 < length:
                    # Few cells reached so far: copy the maze and
                    # mark them, cheaper than expanding the mask.
                    g = bytearray(w + length + w + 1)
                    g[w:w + length] = chunk
                    orig_e = length - 1 - e if flipped else e
                    g[w + orig_e] = 46
                    if flipped:
                        fl = [w + length - 1 - idx for idx in fl]
                    else:
                        fl = [w + idx for idx in fl]
                    bits = bin(reached)
                    off = length - len(bits)
                    i = bits.find("1")
                    while i >= 0:
                        idx = off + i
                        if flipped:
                            idx = length - 1 - idx
                        g[w + idx] = 35
                        i = bits.find("1", i + 1)
                    return cell_bfs(g, w, fl, w + orig_e, dist, 46, 35)
                # Expand the unreached-open mask into a byte grid.
                global EXP
                if EXP is None:
                    EXP = [bytes((b >> k) & 1 for k in range(7, -1, -1))
                           for b in range(256)]
                packed = avail.to_bytes((length + 7) // 8, "big")
                expanded = b"".join(EXP[b] for b in packed)
                pad = len(expanded) - length
                g = bytearray(w + len(expanded) + w + 1)
                g[w:w + len(expanded)] = expanded
                fl = [w + pad + idx for idx in fl]
                return cell_bfs(g, w, fl, w + pad + e, dist, 1, 0)


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as fh:
        data = fh.read()
    if data.endswith(b"\n"):
        data = data[:-1]
    answers = [str(solve(chunk)) for chunk in data.split(b"\n\n")]
    os.umask(0o022)
    os.makedirs("/output", exist_ok=True)
    out = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open("/output/" + out, "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
