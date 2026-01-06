"""
Human-like behavior simulation for mouse, keyboard, and timing patterns.
"""

import asyncio
import random
import math
from typing import Optional, Tuple
from playwright.async_api import Page, Mouse, Keyboard


class BehaviorSimulator:
    """Simulate human-like interaction patterns."""
    
    def __init__(self, page: Page):
        self.page = page
        self.mouse = page.mouse
        self.keyboard = page.keyboard
    
    async def human_click(self, x: int, y: int, button: str = 'left'):
        """Perform a human-like click with natural movement."""
        # Get current mouse position or use random start
        current_pos = await self._get_mouse_position()
        start_x, start_y = current_pos if current_pos else (random.randint(0, 100), random.randint(0, 100))
        
        # Move to target with bezier curve
        await self._bezier_move(start_x, start_y, x, y)
        
        # Small random delay before click
        await asyncio.sleep(random.uniform(0.05, 0.15))
        
        # Click with slight randomness
        await self.mouse.click(x + random.randint(-2, 2), y + random.randint(-2, 2), button=button)
        
        # Small delay after click
        await asyncio.sleep(random.uniform(0.1, 0.3))
    
    async def human_type(self, text: str, typing_speed: Optional[float] = None):
        """Type text with human-like speed and mistakes."""
        if typing_speed is None:
            typing_speed = random.uniform(0.05, 0.15)  # seconds per character
        
        for char in text:
            # Occasional typos (5% chance)
            if random.random() < 0.05:
                wrong_char = random.choice('abcdefghijklmnopqrstuvwxyz')
                await self.keyboard.type(wrong_char)
                await asyncio.sleep(random.uniform(0.1, 0.3))
                await self.keyboard.press('Backspace')
                await asyncio.sleep(random.uniform(0.05, 0.15))
            
            await self.keyboard.type(char)
            
            # Variable typing speed
            delay = typing_speed * random.uniform(0.7, 1.3)
            await asyncio.sleep(delay)
    
    async def human_scroll(self, direction: str = 'down', distance: Optional[int] = None):
        """Perform human-like scrolling with overshooting."""
        if distance is None:
            distance = random.randint(300, 800)
        
        # Scroll in chunks with pauses
        chunk_size = random.randint(50, 150)
        total_scrolled = 0
        
        while total_scrolled < distance:
            scroll_amount = min(chunk_size, distance - total_scrolled)
            
            if direction == 'down':
                await self.page.mouse.wheel(0, scroll_amount)
            else:
                await self.page.mouse.wheel(0, -scroll_amount)
            
            total_scrolled += scroll_amount
            
            # Random pause
            await asyncio.sleep(random.uniform(0.1, 0.5))
        
        # Overshoot and correct (human behavior)
        if random.random() < 0.3:
            overshoot = random.randint(50, 150)
            if direction == 'down':
                await self.page.mouse.wheel(0, overshoot)
                await asyncio.sleep(random.uniform(0.2, 0.4))
                await self.page.mouse.wheel(0, -overshoot // 2)
            else:
                await self.page.mouse.wheel(0, -overshoot)
                await asyncio.sleep(random.uniform(0.2, 0.4))
                await self.page.mouse.wheel(0, overshoot // 2)
    
    async def random_mouse_movement(self, duration: float = 2.0):
        """Perform random mouse movements to simulate human presence."""
        viewport = self.page.viewport_size
        if not viewport:
            return
        
        start_time = asyncio.get_event_loop().time()
        current_x = random.randint(0, viewport['width'])
        current_y = random.randint(0, viewport['height'])
        
        while (asyncio.get_event_loop().time() - start_time) < duration:
            # Move to random position
            target_x = random.randint(0, viewport['width'])
            target_y = random.randint(0, viewport['height'])
            
            await self._bezier_move(current_x, current_y, target_x, target_y)
            
            current_x, current_y = target_x, target_y
            
            # Random pause
            await asyncio.sleep(random.uniform(0.5, 2.0))
    
    async def _bezier_move(self, start_x: int, start_y: int, end_x: int, end_y: int):
        """Move mouse along a bezier curve for natural movement."""
        # Control points for bezier curve
        cp1_x = start_x + (end_x - start_x) * random.uniform(0.2, 0.4)
        cp1_y = start_y + (end_y - start_y) * random.uniform(0.2, 0.4)
        cp2_x = start_x + (end_x - start_x) * random.uniform(0.6, 0.8)
        cp2_y = start_y + (end_y - start_y) * random.uniform(0.6, 0.8)
        
        # Number of steps
        steps = random.randint(20, 40)
        
        for i in range(steps + 1):
            t = i / steps
            
            # Bezier curve calculation
            x = (1 - t) ** 3 * start_x + 3 * (1 - t) ** 2 * t * cp1_x + 3 * (1 - t) * t ** 2 * cp2_x + t ** 3 * end_x
            y = (1 - t) ** 3 * start_y + 3 * (1 - t) ** 2 * t * cp1_y + 3 * (1 - t) * t ** 2 * cp2_y + t ** 3 * end_y
            
            await self.mouse.move(int(x), int(y))
            await asyncio.sleep(random.uniform(0.001, 0.005))
    
    async def _get_mouse_position(self) -> Optional[Tuple[int, int]]:
        """Get current mouse position (approximation)."""
        # Playwright doesn't expose mouse position directly
        # This is a placeholder - in real implementation, track position manually
        return None
    
    async def natural_wait(self, base_time: float, variance: float = 0.3):
        """Wait with natural human-like timing."""
        wait_time = base_time * random.uniform(1 - variance, 1 + variance)
        await asyncio.sleep(wait_time)
    
    async def simulate_reading(self, content_length: int):
        """Simulate reading time based on content length."""
        # Average reading speed: 200-300 words per minute
        words_per_minute = random.uniform(200, 300)
        words = content_length / 5  # Approximate words
        reading_time = (words / words_per_minute) * 60
        
        # Add some randomness
        reading_time *= random.uniform(0.8, 1.5)
        
        await asyncio.sleep(min(reading_time, 30))  # Cap at 30 seconds
    
    async def simulate_tab_switch(self):
        """Simulate tab switching behavior."""
        # Random keyboard shortcut or mouse movement
        if random.random() < 0.5:
            # Simulate Ctrl+Tab
            await self.keyboard.press('Control+Tab')
        else:
            # Simulate mouse movement to tab area
            viewport = self.page.viewport_size
            if viewport:
                await self.mouse.move(
                    random.randint(0, viewport['width'] // 4),
                    random.randint(0, 50)
                )
        
        await asyncio.sleep(random.uniform(0.5, 2.0))
    
    async def idle_behavior(self, duration: float):
        """Simulate idle behavior with occasional micro-movements."""
        start_time = asyncio.get_event_loop().time()
        
        while (asyncio.get_event_loop().time() - start_time) < duration:
            # Occasional small movements
            if random.random() < 0.1:
                viewport = self.page.viewport_size
                if viewport:
                    current_pos = await self._get_mouse_position()
                    if current_pos:
                        x, y = current_pos
                        await self.mouse.move(
                            x + random.randint(-10, 10),
                            y + random.randint(-10, 10)
                        )
            
            await asyncio.sleep(random.uniform(1.0, 5.0))

