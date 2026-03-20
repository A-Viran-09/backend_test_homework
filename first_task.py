import pygame
import random

# Константы игры
SCREEN_WIDTH = 640
SCREEN_HEIGHT = 480
GRID_SIZE = 20
SCREEN_UPDATE_TIME = 20

# Цвета
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)

# Направления движения
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


class GameObject:
    """Базовый класс для игровых объектов."""

    def __init__(self, position, color):
        """Инициализирует базовые атрибуты объекта.

        Args:
            position: Кортеж (x, y) с координатами позиции объекта.
            color: Кортеж (R, G, B) с цветом объекта.
        """
        self.position = position
        self.body_color = color

    def draw(self, surface):
        """Отрисовывает объект на игровой поверхности.

        Метод предназначен для переопределения в дочерних классах.

        Args:
            surface: Объект pygame.Surface для отрисовки.
        """
        pass


class Apple(GameObject):
    """Класс, описывающий яблоко и действия с ним."""

    def __init__(self):
        """Задаёт цвет яблока и устанавливает начальную позицию."""
        # Инициализируем базовый класс, позиция будет установлена в randomize_position
        super().__init__((0, 0), RED)
        self.randomize_position()

    def randomize_position(self):
        """Устанавливает случайное положение яблока на игровом поле.

        Координаты выбираются так, чтобы яблоко оказалось в пределах игрового поля
        и выровнено по сетке.
        """
        x = random.randint(0, (SCREEN_WIDTH // GRID_SIZE) - 1) * GRID_SIZE
        y = random.randint(0, (SCREEN_HEIGHT // GRID_SIZE) - 1) * GRID_SIZE
        self.position = (x, y)

    def draw(self, surface):
        """Отрисовывает яблоко на игровой поверхности.

        Args:
            surface: Объект pygame.Surface для отрисовки.
        """
        pygame.draw.rect(
            surface,
            self.body_color,
            (self.position[0], self.position[1], GRID_SIZE, GRID_SIZE)
        )


class Snake(GameObject):
    """Класс, описывающий змейку и её поведение."""

    def __init__(self):
        """Инициализирует начальное состояние змейки."""
        # Начальная позиция в центре экрана, выровненная по сетке
        start_x = (SCREEN_WIDTH // 2 // GRID_SIZE) * GRID_SIZE
        start_y = (SCREEN_HEIGHT // 2 // GRID_SIZE) * GRID_SIZE
        start_position = (start_x, start_y)

        super().__init__(start_position, GREEN)
        self.positions = [self.position]
        self.length = 1
        self.direction = RIGHT
        self.next_direction = None

    def update_direction(self, next_direction):
        """Обновляет направление движения змейки.

        Предотвращает разворот на 180 градусов.

        Args:
            next_direction: Кортеж (x, y) с желаемым направлением.
        """
        if next_direction:
            # Проверка на обратное направление
            if (next_direction[0] * -1, next_direction[1] * -1) != self.direction:
                self.next_direction = next_direction

    def move(self):
        """Обновляет позицию змейки на одну ячейку.

        Добавляет новую голову в начало списка и удаляет хвост,
        если длина змейки не увеличилась.
        """
        # Применяем буферизированное направление
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

        head_x, head_y = self.positions[0]
        dir_x, dir_y = self.direction

        new_head = (head_x + dir_x * GRID_SIZE, head_y + dir_y * GRID_SIZE)
        self.positions.insert(0, new_head)

        # Если текущая длина списка больше заданной длины змейки, удаляем хвост
        # Это реализует логику "затирания следа" через обновление списка координат
        if len(self.positions) > self.length:
            self.positions.pop()

    def draw(self, surface):
        """Отрисовывает змейку на экране.

        Args:
            surface: Объект pygame.Surface для отрисовки.
        """
        for position in self.positions:
            pygame.draw.rect(
                surface,
                self.body_color,
                (position[0], position[1], GRID_SIZE, GRID_SIZE)
            )

    def get_head_position(self):
        """Возвращает позицию головы змейки.

        Returns:
            Кортеж (x, y) с координатами головы.
        """
        return self.positions[0]

    def reset(self):
        """Сбрасывает змейку в начальное состояние после столкновения."""
        start_x = (SCREEN_WIDTH // 2 // GRID_SIZE) * GRID_SIZE
        start_y = (SCREEN_HEIGHT // 2 // GRID_SIZE) * GRID_SIZE
        
        self.position = (start_x, start_y)
        self.positions = [self.position]
        self.length = 1
        self.direction = RIGHT
        self.next_direction = None


def handle_keys():
    """Обрабатывает нажатия клавиш для изменения направления движения.

    Returns:
        Кортеж (x, y) с направлением или None, если клавиши не нажаты.
    """
    keys = pygame.key.get_pressed()
    if keys[pygame.K_UP]:
        return UP
    elif keys[pygame.K_DOWN]:
        return DOWN
    elif keys[pygame.K_LEFT]:
        return LEFT
    elif keys[pygame.K_RIGHT]:
        return RIGHT
    return None


def main():
    """Основная функция игры, содержащая игровой цикл."""
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Snake Game")
    clock = pygame.time.Clock()

    snake = Snake()
    apple = Apple()

    running = True
    while running:
        # Обработка событий выхода
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Обработка ввода
        key_direction = handle_keys()
        snake.update_direction(key_direction)

        # Движение змейки
        snake.move()

        # Проверка: змейка съела яблоко
        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position()
            # Убедимся, что яблоко не появилось внутри змейки
            while apple.position in snake.positions:
                apple.randomize_position()

        # Проверка: столкновение с самой собой
        if snake.get_head_position() in snake.positions[1:]:
            snake.reset()
            apple.randomize_position()

        # Проверка: столкновение со стенами (выход за границы поля)
        head_x, head_y = snake.get_head_position()
        if head_x < 0 or head_x >= SCREEN_WIDTH or head_y < 0 or head_y >= SCREEN_HEIGHT:
            snake.reset()
            apple.randomize_position()

        # Отрисовка
        # Очистка экрана (затирание следа предыдущего кадра)
        screen.fill(BLACK)
        
        snake.draw(screen)
        apple.draw(screen)

        # Обновление экрана
        pygame.display.update()
        
        # Контроль скорости игры (20 кадров в секунду)
        clock.tick(SCREEN_UPDATE_TIME)

    pygame.quit()


if __name__ == '__main__':
    main()