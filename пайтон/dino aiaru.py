import os

# Создаем игровое поле (9 пустых клеток)
board = [" " for _ in range(9)]


def print_board():
  """Функция для отрисовки игрового поля"""
  # Очищаем консоль перед каждым ходом для красоты
  os.system('clear')

  print("=== КРЕСТИКИ-НОЛИКИ ===")
  print(" Номера клеток:")
  print(" 1 | 2 | 3 ")
  print("---+---+---")
  print(" 4 | 5 | 6 ")
  print("---+---+---")
  print(" 7 | 8 | 9 \n")

  print(" Текущее поле:")
  print(f" {board[0]} | {board[1]} | {board[2]} ")
  print("---+---+---")
  print(f" {board[3]} | {board[4]} | {board[5]} ")
  print("---+---+---")
  print(f" {board[6]} | {board[7]} | {board[8]} \n")


def check_win(player):
  """Проверка: выиграл ли текущий игрок"""
  win_combinations = [
      (0, 1, 2),
      (3, 4, 5),
      (6, 7, 8),  # Горизонтали
      (0, 3, 6),
      (1, 4, 7),
      (2, 5, 8),  # Вертикали
      (0, 4, 8),
      (2, 4, 6)  # Диагонали
  ]
  for a, b, c in win_combinations:
    if board[a] == board[b] == board[c] == player:
      return True
  return False


def check_draw():
  """Проверка на ничью (если нет пустых клеток)"""
  return " " not in board


def main():
  current_player = "X"

  while True:
    print_board()

    # Запрос хода у игрока с проверкой ввода
    try:
      move = int(
          input(f"Игрок '{current_player}', выбери клетку (1-9): ")) - 1
    except ValueError:
      input("Ошибка! Введи цифру от 1 до 9. Нажми Enter, чтобы продолжить...")
      continue

    # Проверка корректности введенного номера
    if move < 0 or move > 8:
      input(
          "Неверный номер клетки! Выбери от 1 до 9. Нажми Enter, чтобы продолжить..."
      )
      continue

    # Проверка: свободна ли клетка
    if board[move] != " ":
      input("Эта клетка уже занята! Нажми Enter, чтобы продолжить...")
      continue

    # Делаем ход
    board[move] = current_player

    # Проверяем победу
    if check_win(current_player):
      print_board()
      print(f"🎉 Поздравляем! Игрок '{current_player}' победил!")
      break

    # Проверяем ничью
    if check_draw():
      print_board()
      print("🤝 Ничья! Поле заполнено.")
      break

    # Смена игрока
    current_player = "O" if current_player == "X" else "X"


if __name__ == "__main__":
  main()