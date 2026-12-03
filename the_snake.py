from random import choice, randint

import pygame

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
SCREEN_CENTER = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвет фона - черный:
BOARD_BACKGROUND_COLOR = (0, 0, 0)

# Цвет границы ячейки
BORDER_COLOR = (93, 216, 228)

# Цвет яблока
APPLE_COLOR = (255, 0, 0)

# Цвет змейки
SNAKE_COLOR = (0, 255, 0)

# Скорость змейки
SPEED = 5

# Триггеры для изменения скорости змейки
SNAKE_LENGHT_SHORT = 5
SNAKE_LENGHT_MIDDLE = 10
SNAKE_LENGHT_LONG = 15

# Прирост скорости змейки
START = 0
SLOW = 2
FAST = 3
CRAZY = 5

# Настройка игрового окна:
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pygame.display.set_caption('Змейка')

# Настройка времени:
clock = pygame.time.Clock()


class GameObject:
    """Представляет объект игрового поля.

    Attributes:
        body_color (tuple): цвет объекта.
        position (tuple): координаты объекта
    """

    def __init__(
            self,
            body_color: tuple = BOARD_BACKGROUND_COLOR,
            position: tuple = SCREEN_CENTER
    ) -> None:
        """Инициализация базового класса.

        Args:
            body_color (tuple, optional): Цвет объекта.
            По умолчанию BOARD_BACKGROUND_COLOR.
            position (tuple, optional): Координаты объекта.
            По умолчанию SCREEN_CENTER.
        """
        self.body_color = body_color
        self.position = position

    def draw(self) -> None:
        """Метод определяется в дочерних классах.

        Raises:
            NotImplementedError: Не определен в дочернем классе
        """
        raise NotImplementedError('Метод невозможно использовать в GameObject')

    def draw_cell(self,
                  position: tuple,
                  body_color: tuple,
                  border_color: tuple
                  ) -> None:
        """Закрашивание ячейки.

        Args:
            position (tuple): Координаты верхнего левого угла ячейки
            body_color (tuple): Цвет ячейки RGB
            border_color (tuple): Цвет границ ячейки RGB
        """
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, body_color, rect)
        pygame.draw.rect(screen, border_color, rect, 1)


class Apple(GameObject):
    """Представляет класс "Яблоко", наследованный от GameObject.

    Attributes:
        body_color (tuple): цвет яблока (по умолчанию APPLE_COLOR).
        position (tuple): координаты яблока (по умолчанию None).
    """

    def __init__(self,
                 body_color: tuple = APPLE_COLOR,
                 position: tuple = SCREEN_CENTER
                 ) -> None:
        """Инициализация класса Apple

        Args:
            body_color (tuple, optional): Цвет яблока.
            По умолчанию APPLE_COLOR.
            position (tuple, optional): Координаты яблока. По умолчанию None.
        """
        super().__init__(body_color, position)
        self.position = self.randomize_position([SCREEN_CENTER])

    def randomize_position(self,
                           occuped_positions: list[tuple]
                           ) -> tuple:
        """Устанавливает случайные координаты яблока на игровом поле
        с учетом уже занятых координат.

        Args:
            occuped_positions (list[tuple]): Список кортежей
            с координатами змейки.

        Returns:
            tuple: Координаты яблока.
        """
        while True:
            apple_x = randint(0, GRID_WIDTH - 1) * GRID_SIZE
            apple_y = randint(0, GRID_HEIGHT - 1) * GRID_SIZE
            if (apple_x, apple_y) not in occuped_positions:
                return (apple_x, apple_y)

    def draw(self) -> None:
        """Отрисовка яблока с помощью метода draw_cell()"""
        self.draw_cell(self.position, self.body_color, BORDER_COLOR)


class Snake(GameObject):
    """Представляет класс "Змейка", наследованный от GameObject.

    Attributes:
        body_color (tuple): цвет змейки (по умолчанию SNAKE_COLOR).
        lenght (int): длина змейки (по умолчанию одна ячейка).
        positions (list): список координат тела змейки
        (изначально координаты центра игрового поля).
        direction (tuple): направление движения змейки (по умолчанию вправо).
        next_direction (tuple): направление движения змейки
        под управлением пользователя.
        last (tuple): координаты хвоста змейки (последней ячейки).
    """

    def __init__(self, body_color: tuple = SNAKE_COLOR):
        """Инициализация класса Snake.

        Args:
            body_color (tuple, optional): Цвет змейки.
            По умолчанию SNAKE_COLOR.
        """
        super().__init__(body_color)
        self.reset()
        self.direction = RIGHT

    def get_head_position(self) -> tuple:
        """Получение координат головы змейки.

        Returns:
            tuple: Координаты головы змейки.
        """
        return self.positions[0]

    def move(self) -> None:
        """Реализация движения змейки.
        Получает координаты головы змейки методом get_head_position().
        Изменяет текущие координаты головы змейки
        в зависимости от направления движения и размера ячейки.
        Обрабатывает выход змейки за границы игрового поля.
        Удаляет "хвост" змейки.
        """
        x, y = self.get_head_position()
        new_head_position_dx = (x + self.direction[0] * GRID_SIZE)
        new_head_position_dy = (y + self.direction[1] * GRID_SIZE)

        # Проход змейки сквозь границы игрового поля
        new_head_position_dx = new_head_position_dx % SCREEN_WIDTH
        new_head_position_dy = new_head_position_dy % SCREEN_HEIGHT

        # Кортеж с новыми координатами головы змейки
        new_head_position = (new_head_position_dx, new_head_position_dy)

        # Замена координат головы змейки на новые и удаление последней ячейки
        self.positions.insert(0, new_head_position)
        self.last = self.positions[-1]
        if len(self.positions) > self.lenght:
            del self.positions[-1]

    def set_speed_up(self) -> int:
        """Изменение скорости змейки.

        Returns:
            int: величина прироста скорости змейки.
        """
        if self.lenght > SNAKE_LENGHT_LONG:
            return CRAZY
        elif self.lenght > SNAKE_LENGHT_MIDDLE:
            return FAST
        elif self.lenght > SNAKE_LENGHT_SHORT:
            return SLOW
        return START

    def reset(self):
        """Восстанавливает исходные значения длины и координат ячеек змейки.
        Устанавливает случайное направление движения змейки.
        """
        self.lenght = 1
        self.positions = [SCREEN_CENTER]
        self.direction = choice([RIGHT, LEFT, UP, DOWN])
        self.next_direction = None
        self.last = None

    def draw(self) -> None:
        """Отрисовка головы и тела змейки методом draw_sell().
        Затирание хвоста змейки методом draw_cell().
        """
        # Отрисовка тела змейки
        for position in self.positions[:-1]:
            self.draw_cell(position, self.body_color, BORDER_COLOR)

        # Отрисовка головы змейки
        self.draw_cell(self.get_head_position(), self.body_color, BORDER_COLOR)

        # Затирание последнего сегмента
        if self.last:
            self.draw_cell(self.last,
                           BOARD_BACKGROUND_COLOR,
                           BOARD_BACKGROUND_COLOR
                           )

    def update_direction(self) -> None:
        """Обновляет направление змейки после указания игроком."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None


def handle_keys(game_object: Snake) -> None:
    """Обработка действий пользователя.

    Args:
        game_object (Snake): Экзмепляр класса Snake
    """
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif event.key == pygame.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif event.key == pygame.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pygame.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def main():
    """Реализация основной логики программы."""
    pygame.init()

    apple = Apple()
    snake = Snake()

    while True:
        clock.tick(SPEED + snake.set_speed_up())
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        # Проверка столкновения с яблоком.
        if snake.get_head_position() == apple.position:
            snake.lenght += 1
            apple.position = apple.randomize_position(snake.positions)

        # Очистка экрана после столкновения змейки с собой.
        if snake.get_head_position() in snake.positions[1:]:
            snake.reset()
            screen.fill(BOARD_BACKGROUND_COLOR)

        apple.draw()
        snake.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
