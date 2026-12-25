# AI log: Використовував Gemini як ментора.
# Ментор допоміг розібратися, як побудувати логіку жадібного алгоритму для видачі решти.


def make_change(amount: int, coins=(1, 2, 5, 10, 20, 50)):
    wallet = []
    for coin in sorted(coins, reverse=True):
        if coin <= 0:
            return None
        while coin <= amount:
            wallet.append(coin)
            amount -= coin
    if amount == 0:
        return wallet
    else:
        return None


if __name__ == '__main__':
    assert make_change(68) == [50, 10, 5, 2, 1]
    assert make_change(0) == []
    assert make_change(7, (2, 5)) == [5, 2]
    assert make_change(3, (2, 5)) is None
    print(make_change(6, (1, 3, 4)))

# ні: 4+3; 4+1; 3+1; 3+4; 1+3; 1+4
# так: 3 + 3; 1+1+1+1+1+1; 4+1+1
# найкращий варіант з найменшою к-тю монет (3+3)
