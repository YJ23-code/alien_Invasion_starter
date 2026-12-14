"""
Program Name: Attacked by Rebels - Track 2
Author: Yasir
Purpose: Create a themed mission start mission button
Starter Code Links: Alien Invasion in class tutorial
Date updated: 12/13/2026
"""





import pygame
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from alien_invasion import AlienInvasion

class Button:
        """A class to represent a button in the game."""

        def __init__(self,game: "AlienInvasion", msg):
            """Initialize button attributes."""
            self.screen = game.screen
            self.screen_rect = self.screen.get_rect()
            # set the dimensions and properties of the button
            self.width, self.height = 320, 65
            self.button_color = (15, 15, 25)
            self.hover_color = (50, 50, 65)
            self.text_color = (255, 215, 0)
            self.font = pygame.font.SysFont("Arial", 32, bold=True)
            self.rect = pygame.Rect(0, 0, self.width, self.height)
            self.rect.center = self.screen_rect.center
            self._prep_msg(msg)

        def _prep_msg(self, msg):
                """Turn msg into a rendrered image and center text on button"""
                self.msg_image = self.font.render(
                    msg, True, self.text_color, self.button_color
                )
                self.msg_image_rect = self.msg_image.get_rect()
                self.msg_image_rect.center = self.rect.center

        def draw_button(self):
            """Draw the button with a gold border."""

            if self.rect.collidepoint(pygame.mouse.get_pos()):
                color = self.hover_color
            else:
                color = self.button_color

            pygame.draw.rect(
                self.screen, color,
                self.rect, border_radius=8
            )

            pygame.draw.rect(
                self.screen, self.text_color,
                self.rect, width=2, border_radius=8
            )

            self.screen.blit(self.msg_image, self.msg_image_rect)