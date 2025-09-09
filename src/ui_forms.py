import pygame
from src.auth import register, login

def text_input(screen, prompt, font, y, hidden=False):
    input_text = ""
    active = True
    while active:
        screen.fill((30, 30, 30))
        text = font.render(prompt + input_text if not hidden else prompt + "*" * len(input_text), True, (255, 255, 255))
        screen.blit(text, (50, y))
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    active = False
                elif event.key == pygame.K_BACKSPACE:
                    input_text = input_text[:-1]
                else:
                    input_text += event.unicode
    return input_text

def login_screen(screen):
    font = pygame.font.Font(None, 40)
    username = text_input(screen, "Username: ", font, 200)
    password = text_input(screen, "Password: ", font, 260, hidden=True)

    success, msg = login(username, password)
    return success, msg, username

def register_screen(screen):
    font = pygame.font.Font(None, 40)
    username = text_input(screen, "New Username: ", font, 200)
    password = text_input(screen, "New Password: ", font, 260, hidden=True)

    success, msg = register(username, password)
    return success, msg, username
