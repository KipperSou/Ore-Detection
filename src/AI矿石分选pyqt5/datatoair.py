def new_1(x):
    a = [
        [1, 2, 3, 4],
        [5, 6, 7, 8],
        [9, 10, 11, 12],
        [13, 14, 15, 16],
        [17, 18, 19, 20],
        [21, 22, 23, 24],
        [25, 26, 27, 28],
        [29, 30, 31, 32]
    ]

    for i in range(len(a)):
        for j in range(len(a[0])):
            if a[i][j] == x:
                return i
    return -1  # 如果找不到则返回 -1

# 示例用法
# x = 15
# print(new_1(x))  # 输出 3
def new_h1(x):
    a = [
        [1, 2, 3, 4],
        [5, 6, 7, 8],
        [9, 10, 11, 12],
        [13, 14, 15, 16],
        [17, 18, 19, 20],
        [21, 22, 23, 24],
        [25, 26, 27, 28],
        [29, 30, 31, 32]
    ]

    index = -1
    for i in range(len(a)):
        for j in range(len(a[0])):
            if a[i][j] == x:
                index = j
                break

    if index != -1 and index < 3:
        return 4 - index - 1
    else:
        return 0

# 示例用法
# x = 14
# print(new_h1(x))  # 输出 2
def getW_1(x, y):

    j = new_h1(x)
    k = new_1(x)
    if k >= 0:
        x = x - k * 4
        y = x + j

    if x == 1:
        if y == 1:
            return '0001'
        elif y == 2:
            return '0011'
        elif y == 3:
            return '0111'
        elif y == 4:
            return '1111'
    elif x == 2:
        if y == 2:
            return '0010'
        elif y == 3:
            return '0110'
        elif y == 4:
            return '1110'
    elif x == 3:
        if y == 3:
            return '0100'
        elif y == 4:
            return '1100'
    elif x == 4:
        if y == 4:
            return '1000'
    else:
        return  '0000'



# 示例用法
# x = 14
# y = 2
# print(getW_1(x, y))  # 输出 '0011'
def getW(x, y):
    k = new_1(x)
    if k >= 1:
        x -= k * 4
        y -= k * 4

    # print('x:', x, ', y:', y)  # 可以用于调试

    if x == 1:
        if y == 1:
            return '0001'
        elif y == 2:
            return '0011'
        elif y == 3:
            return '0111'
        elif y == 4:
            return '1111'
    elif x == 2:
        if y == 2:
            return '0010'
        elif y == 3:
            return '0110'
        elif y == 4:
            return '1110'
    elif x == 3:
        if y == 3:
            return '0100'
        elif y == 4:
            return '1100'
    elif x == 4:
        if y == 4:
            return '1000'

# 示例用法
# x = 14
# y = 2
# print(getW(x, y))  # 输出 '0011'
def getG(x):
    a = ['1000', '1001', '1010', '1011', '1100', '1101', '1110', '1111']
    if 0 <= x < len(a):
        return a[x]
    else:
        return '0000'  # 如果没有匹配，返回默认值

# 示例用法
# x = 2
# print(getG(x))  # 输出 '1010'
def exec_air(x1, x2):
    a = [
        [1, 2, 3, 4],
        [5, 6, 7, 8],
        [9, 10, 11, 12],
        [13, 14, 15, 16],
        [17, 18, 19, 20],
        [21, 22, 23, 24],
        [25, 26, 27, 28],
        [29, 30, 31, 32]
    ]

    for i in range(8):
        if x1 in a[i] and x2 in a[i]:
            return 1

    return 0

# 示例用法
# x1 = 5
# x2 = 14
# print(exec_air(x1, x2))  # 输出 0
def new_q(x):
    a = [
        [1, 2, 3, 4],
        [5, 6, 7, 8],
        [9, 10, 11, 12],
        [13, 14, 15, 16],
        [17, 18, 19, 20],
        [21, 22, 23, 24],
        [25, 26, 27, 28],
        [29, 30, 31, 32]
    ]

    for row in range(8):
        for col in range(4):
            if a[row][col] == x:
                return col

    return -1  # 如果未找到 x，返回 -1（或其他适当的标志）

# 示例用法
# x = 15
# print(new_q(x))  # 输出 2
def getW_2(x, y):
    n = new_1(y)
    j = new_q(x)
    k = new_1(x)
    if k >= 0:
        x = y - new_q(y) - n * 4
        y -= n * 4

    # print('前面个数j:', j, '，差几个区域n：', n, '，x:', x, ',y:', y)  # 可以用于调试

    if x == 1:
        if y == 1:
            return '0001'
        elif y == 2:
            return '0011'
        elif y == 3:
            return '0111'
        elif y == 4:
            return '1111'
    elif x == 2:
        if y == 2:
            return '0010'
        elif y == 3:
            return '0110'
        elif y == 4:
            return '1110'
    elif x == 3:
        if y == 3:
            return '0100'
        elif y == 4:
            return '1100'
    elif x == 4:
        if y == 4:
            return '1000'

# 示例用法
# x = 14
# y = 2
# print(getW_2(x, y))  # 输出 '0011'
def binary_to_hex(binary_str):
    hex_chars = '0123456789ABCDEF'
    binary_value = 0

    # 将二进制字符串转换为整数
    for i in range(len(binary_str)):
        if binary_str[i] == '1':
            binary_value |= (1 << (len(binary_str) - i - 1))

    # 将整数转换为十六进制字符串
    hex_result = ''
    while binary_value != 0:
        hex_result = hex_chars[binary_value % 16] + hex_result
        binary_value //= 16

    return hex_result



# 示例用法
# binary_str = '1101'
# print(binary_to_hex(binary_str))  # 输出 'D'
def zym_to_air(x1: object, x2: object) -> object:
    """

    :rtype: object
    """
    par_m = ''
    str_result = ''

    if exec_air(x1, x2) == 1:
        str_result = getG(new_1(x1)) + getW(x1, x2)
    else:
        par_t = getG(new_1(x1)) + getW_1(x1, new_h1(x1))
        h = new_1(x1)
        k = new_1(x2)
        s = ''
        if k - h > 1:
            for i in range(h + 1, k):
                s += getG(new_1((i + 1) * 4)) + '1111'
        par_m += s
        str_result = par_t + par_m + getG(new_1(x2)) + getW_2(x1, x2)

    try:
        return binary_to_hex(str_result)
    except:
        return '00'

# 示例用法
# x1 = 2
# x2 = 2
#  print(zym_to_air(x1, x2))  # 输出对应的十六进制字符串
def divide_by_32(x, y):
    if (y // 32) != 0:
        result_value = x // (y // 32)
        if 0 <= result_value < 1:
            return 1
        else:
            return result_value
    else:
        return 0
# def zym_to_air1(x1, x2, x3):
#     str_result = ''
#     result = ''
#     if x1 >= 0 or x2 >= 0:
#         x1 = divide_by_32(x1, x3)
#
#         x2 = divide_by_32(x2, x3)
#
#         if exec_air(x1, x2) == 1:
#             str_result = getG(new_1(x1)) + getW(x1, x2)
#         else:
#
#             new_1_result = new_1(x1)
#             print(f"new_1(x1) returned: {new_1_result}")
#             g_result = getG(new_1_result)
#             print(f"getG(new_1(x1)) returned: {g_result}")
#             new_h1_result = new_h1(x1)
#             w_result = getW_1(x1, new_h1_result)
#             print(f"getW_1(x1, new_h1(x1)) returned: {w_result}")
#
#             # print("aaaaaaaaaaa"+str(new_h1(x1)))
#             par_t = getG(new_1(x1)) + getW_1(x1, new_h1(x1))
#             h = new_1(x1)
#             k = new_1(x2)
#             s = ''
#             if k - h > 1:
#                 for i in range(h + 1, k):
#                     s += getG(new_1((i + 1) * 4)) + '1111'
#
#             str_result = par_t + s + getG(new_1(x2)) + getW_2(x1, x2)
#         try:
#             return binary_to_hex(str_result)
#         except:
#             return '00'
def find_min(int_args: list) -> int:
    """

    :rtype: object
    """
    return min(int_args)

def play_music(file: object, pygame: object = None) -> object:
    pygame.mixer.init()
    pygame.mixer.music.load(file)
    pygame.mixer.music.play()