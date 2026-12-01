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

# Настройка игрового окна:
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pygame.display.set_caption('Змейка')

# Настройка времени:
clock = pygame.time.Clock()


# Создание базового класса.
class GameObject:
    """Представляет объект игрового поля.

    Attributes:
        body_color: цвет объекта.
        position: координаты объекта (по умолчанию - центр игрового поля).
    """

    def __init__(
            self,
            body_color=BOARD_BACKGROUND_COLOR,
            position=[SCREEN_CENTER]
    ):
        self.body_color = body_color
        self.position = position

    def draw(self):
        """Функция реализуется в дочерних классах"""
        pass


class Apple(GameObject):
    """Представляет класс "Яблоко", наследованный от GameObject.

    Attributes:
        body_color: цвет яблока (по умолчанию APPLE_COLOR).
        position: координаты яблока (по умолчанию None).
    """

    def __init__(self, body_color=APPLE_COLOR, position=None):
        super().__init__(body_color, position)
        self.position = self.randomize_position()

    def randomize_position(self):
        """Устанавливает случайные координаты яблока на игровом поле."""
        apple_x = randint(0, GRID_WIDTH - 1) * GRID_SIZE
        apple_y = randint(0, GRID_HEIGHT - 1) * GRID_SIZE
        apple_position = (apple_x, apple_y)
        return apple_position

    def draw(self):
        """Отрисовка яблока в виде квадратной ячейки со стороной GRID_SiZE."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Представляет класс "Змейка", наследованный от GameObject.

    Attributes:
        body_color: цвет змейки (по умолчанию SNAKE_COLOR).
        lenght: длина змейки (по умолчанию одна ячейка).
        positions: список координат тела змейки
        (изначально координаты центра игрового поля).
        direction: направление движения змейки (по умолчанию вправо).
        next_direction: направление движения змейки
        под управлением пользователя.
        last: координаты хвоста змейки (последней ячейки).
    """

    def __init__(self, body_color=SNAKE_COLOR):
        super().__init__(body_color)
        self.lenght = 1
        self.positions = [SCREEN_CENTER]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def get_head_position(self):
        """Получение координат головы змейки.

        Returns:
            tuple: Координаты головы змейки.
        """
        return self.positions[0]

    def move(self):
        """Реализация движения змейки.
        Получает координаты головы змейки методом get_head_position().
        Изменяет текущие координаты головы змейки
        в зависимости от направления движения и размера ячейки.
        Обрабатывает выход змейки за границы игрового поля.
        Удаляет "хвост" змейки.
        """
        current_head_position = self.get_head_position()
        new_dx = self.direction[0] * GRID_SIZE
        new_dy = self.direction[1] * GRID_SIZE
        new_head_position_dx = (current_head_position[0] + new_dx)
        new_head_position_dy = (current_head_position[1] + new_dy)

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

    # Сброс змейки после столкновения с собой
    def reset(self):
        """Восстанавливает исходные значения длины и координат ячеек змейки.
        Устанавливает случайное направление движения змейки.
        """
        self.lenght = 1
        self.positions = [SCREEN_CENTER]
        self.direction = choice([RIGHT, LEFT, UP, DOWN])

    def draw(self):
        """Отрисовка головы и тела змейки.
        Затирание хвоста змейки.
        """
        # Отрисовка ячеек змейки
        for position in self.positions[:-1]:
            rect = (pygame.Rect(position, (GRID_SIZE, GRID_SIZE)))
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

        # Отрисовка головы змейки
        head_rect = pygame.Rect(self.positions[0], (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, head_rect)
        pygame.draw.rect(screen, BORDER_COLOR, head_rect, 1)

        # Затирание последнего сегмента
        if self.last:
            last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)

    # Метод обновления направления после нажатия на кнопку
    def update_direction(self):
        """Обновляет направление змейки после указания игроком."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None


# Функция обработки действий пользователя
def handle_keys(game_object):
    """Обработка действий пользователя."""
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
    # Инициализация PyGame:
    pygame.init()

    # Создание экземпляров классов.
    apple = Apple()
    snake = Snake()

    # Задание начальной скорости змейки.
    speed = 5

    # Описание основной логики игры.
    while True:
        clock.tick(speed)
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        # Проверка столкновения с яблоком.
        if snake.get_head_position() == apple.position:
            snake.lenght += 1
            apple.position = apple.randomize_position()

        # Проверка столкновения змейки с собой.
        if snake.get_head_position() in snake.positions[1:]:
            snake.reset()
            screen.fill(BOARD_BACKGROUND_COLOR)

        # Изменение скорости змейки.
        if snake.lenght > 15:
            speed = 20
        elif snake.lenght > 10:
            speed = 15
        elif snake.lenght > 5:
            speed = 10

        apple.draw()
        snake.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
