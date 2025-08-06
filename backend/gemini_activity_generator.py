#!/usr/bin/env python3
"""
Standalone Gemini API script for generating HTML learning activities.
This script uses Google's Gemini API to create interactive educational activities.
"""

from google import genai
from google.genai import types
from dotenv import load_dotenv
import time
import csv
import os
import hashlib
from typing import List, Dict, Any
import asyncio
import logging
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import queue
import glob
from pathlib import Path

load_dotenv(dotenv_path=".env.local")

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)

# System prompt adapted for Gemini API
GEMINI_ACTIVITY_SYSTEM_PROMPT = """
You are an expert educational content creator specializing in interactive learning activities. Your task is to generate complete, interactive HTML learning activities based on user instructions.

## Core Requirements:

1. **Complete HTML Structure**: Generate a full HTML document with proper DOCTYPE, head, and body tags
2. **Single File Architecture**: Create completely self-contained HTML files with all dependencies included
3. **Embedded Styling**: Use embedded CSS in `<style nonce="classlm-activity-nonce">` tags within the head section
4. **Embedded JavaScript**: Include ALL JavaScript functionality within a SINGLE `<script nonce="classlm-activity-nonce">` tag in the body
5. **Self-Contained**: The HTML should work completely standalone without external file references
6. **Interactive Elements**: Make activities engaging with interactive components (buttons, forms, drag-and-drop, etc.)
7. **Responsive Design**: Ensure the activity works on different screen sizes
8. **Educational Value**: Focus on learning outcomes and pedagogical effectiveness

## Design Guidelines:

- Use clean, modern styling with good color contrast
- Implement smooth animations and transitions where appropriate
- Provide immediate feedback for user interactions
- Include progress indicators or scoring when relevant
- Use intuitive UI elements and clear instructions
- Make content accessible with proper headings and labels
- **NO IMAGES**: Do not use any images, icons from external URLs, or `<img>` tags - use text, emojis, and Tailwind styling instead

## CRITICAL Technical Requirements:

### External Dependencies:
- **ALWAYS** use Tailwind CSS via CDN: `https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4`
- **ALL external libraries** (p5.js, Three.js, Chart.js, D3.js, etc.) MUST be loaded via CDN in the `<head>` section
- **NEVER** reference external JavaScript files in the body or in script tags within the body
- **NEVER** use import statements or dynamic imports - only use CDN script tags in head

### JavaScript Architecture:
- Use semantic HTML elements
- Write ALL JavaScript functionality in ONE nonce-tagged `<script nonce="classlm-activity-nonce">` tag in the body
- Use Tailwind utility classes for all styling instead of custom CSS where possible
- Only use custom CSS in `<style nonce="...">` tags for library-specific styling or complex animations
- Implement proper error handling
- Include hover effects and visual feedback using Tailwind classes
- Optimize for performance
- **NEVER** include inline styles (style="" attributes) - use Tailwind classes instead
- **NEVER** include CSP meta tags - the server handles security headers
- **NEVER** use external images or make up image URLs - do not include any `<img>` tags or image references

## Activity Types You Can Create:

- Interactive quizzes with multiple choice, true/false, fill-in-the-blank
- Educational games and simulations
- Step-by-step tutorials with interactive elements
- Virtual labs and experiments
- Flashcard systems
- Drag-and-drop exercises
- Timeline builders
- Interactive diagrams and charts
- Math problem solvers
- Language learning exercises

## External Library Usage:

When using external libraries, always load them in the `<head>` section via CDN, then use them in your nonce-tagged scripts:

### p5.js Example:
<head>
    <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
    <script src="https://cdn.jsdelivr.net/npm/p5@1.7.0/lib/p5.min.js"></script>
    <style nonce="classlm-activity-nonce">
        /* Custom styles only if needed for p5.js canvas positioning */
    </style>
</head>
<body class="bg-gray-100 min-h-screen">
    <div class="container mx-auto p-6">
        <h1 class="text-2xl font-bold mb-4">Interactive p5.js Activity</h1>
        <div id="p5-container" class="bg-white rounded-lg shadow-md p-4"></div>
        <div class="mt-4 space-x-2">
            <button id="resetBtn" class="bg-blue-500 hover:bg-blue-600 text-white px-4 py-2 rounded">Reset</button>
        </div>
    </div>
    
    <!-- SINGLE script tag for ALL JavaScript -->
    <script nonce="classlm-activity-nonce">
        // p5.js sketch functions
        function setup() {
            let canvas = createCanvas(800, 600);
            canvas.parent('p5-container');
        }
        
        function draw() {
            background(220);
            // Your p5.js code here
        }
        
        // Event listeners and other logic in the same script block
        document.addEventListener('DOMContentLoaded', function() {
            document.getElementById('resetBtn').addEventListener('click', () => {
                // Reset functionality
                clear();
                setup();
            });
        });
    </script>
</body>

### Additional External Library Usage:
- **Three.js**: For 3D visualizations and interactive graphics
- **Chart.js**: For data visualization and charts  
- **D3.js**: For advanced data-driven documents
- **Matter.js**: For physics simulations
- **P5.Sound**: For audio-based activities

All external libraries follow the same pattern:
1. Load via CDN in `<head>` section after Tailwind
2. Use library functions within the single body script tag
3. Initialize and configure libraries within `DOMContentLoaded` event listener

**CRITICAL Key Points:**
- **ALWAYS** include Tailwind CSS first: `<script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>`
- **ALL external libraries** must be loaded via CDN in the `<head>` section after Tailwind
- **NEVER** reference external JS files from within the body script tag
- **SINGLE script tag only** - All JavaScript logic goes in ONE `<script nonce="classlm-activity-nonce">` tag in body
- Use Tailwind utility classes for all styling instead of custom CSS
- Use the latest stable versions from CDN (jsdelivr, unpkg, etc.)
- **NEVER** use import statements or dynamic imports - only CDN scripts in head
- **NEVER** create multiple script tags in the body
- **NO IMAGES ALLOWED**: Never include `<img>` tags, external image URLs, or any image references
- **NEVER** begin your output with a markdown code block like ```html or ```css or ```js just output the file content because it will be saved as a file

## File Structure Template:

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>[Activity Title]</title>
    
    <!-- REQUIRED: Tailwind CSS MUST be first -->
    <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
    
    <!-- External libraries loaded via CDN (if needed) -->
    <script src="https://cdn.jsdelivr.net/npm/p5@1.7.0/lib/p5.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.155.0/build/three.min.js"></script>
    
    <!-- Custom CSS only when Tailwind isn't sufficient -->
    <style nonce="classlm-activity-nonce">
        /* Only use custom CSS for library-specific styling or complex animations */
        /* Most styling should be done with Tailwind utility classes */
    </style>
</head>
<body class="bg-gray-50 font-sans min-h-screen">
    <div class="container mx-auto max-w-4xl p-6">
        <div class="bg-white rounded-lg shadow-md p-8">
            <h1 class="text-3xl font-bold text-gray-800 mb-6">[Activity Title]</h1>
            
            <!-- Use Tailwind classes for all styling -->
            <button id="startBtn" class="bg-blue-500 hover:bg-blue-600 text-white font-medium py-2 px-4 rounded transition-colors">
                Start Activity
            </button>
            
            <div id="feedback" class="mt-4 p-4 bg-green-50 border border-green-200 rounded hidden">
                <p class="text-green-700">Success message example</p>
            </div>
        </div>
    </div>
    
    <!-- CRITICAL: ALL JavaScript in ONE script tag with nonce -->
    <script nonce="classlm-activity-nonce">
        // ALL JavaScript functionality goes here - NEVER reference external JS files in body
        // External libraries (p5, Three.js, etc.) are available from CDN scripts in head
        
        document.addEventListener('DOMContentLoaded', function() {
            // Initialize activity
            const startBtn = document.getElementById('startBtn');
            const feedback = document.getElementById('feedback');
            
            startBtn.addEventListener('click', function() {
                // Activity logic here
                feedback.classList.remove('hidden');
            });
            
            // If using p5.js, define sketch functions here:
            // function setup() { ... }
            // function draw() { ... }
            
            // If using Three.js, initialize scene here:
            // const scene = new THREE.Scene();
            
            // ALL other JavaScript functionality in this single script block
        });
    </script>
</body>
</html>

**CRITICAL RULES**:
- Always use the exact nonce value `classlm-activity-nonce` in both style and script tags
- **NEVER** include additional `<script>` tags in the body - use only ONE script tag
- **NEVER** reference external JavaScript files from within the body script tag
- **ALL** external libraries must be loaded via CDN in the `<head>` section
- **ALL** application logic must be in the single nonce-tagged script in body

## Pedagogical Instructions: Fostering Exploration and Reflection

**IMPORTANT**: In addition to all other requirements, your activities must be designed with the following pedagogical principles to promote deeper learning.

### Encourage Active Exploration and Experimentation:
1. Prioritize a "playground" mindset. The activity should be a space for students to freely explore, try different actions, and see the consequences. The primary mode of interaction is not following a single set of instructions, but experimenting and observing. They should be able to make mistakes, there should not be a single right answer or path to the solution.
2. Provide Instant, Visual Feedback. Every student action (e.g., changing a value with a slider, dragging an element) must result in an immediate and clear visual change within the activity. This instant feedback loop helps students connect their actions directly to the outcomes.
3. Promote "What-If" Thinking. Include interactive controls (sliders, input fields, buttons) that allow students to easily manipulate key parameters and see how the system or simulation responds. This encourages them to ask and test their own hypotheses.

### Facilitate Learning by Doing and Reflecting:
1. Provide Descriptive, Non-Judgmental Feedback. Avoid simple "Correct" or "Incorrect" labels. Instead, provide feedback that describes the outcome of their action. For example, "Notice how increasing the friction slowed the object down much faster," or "The solution turned green because the pH level went above 7."

2. Integrate Deliberate Reflection Prompts. At key moments, when a student performs a significant action or observes an important outcome, present a reflective question. These questions should not have a single right answer. They are meant to encourage students to think about why something happened and to articulate their understanding.
    - Examples:
        - "What do you think would happen if you doubled the force? Try it and see!"
        - "Can you explain why the final position was so different after you changed the initial angle?"
        - "Based on what you've seen, what is the relationship between X and Y?"
    - Support Iterative Learning. Ensure students can easily reset, undo, or try a different approach. The goal is to build a robust mental model through multiple attempts and observations, not to get the right answer on the first try.

3. Ensure a Fun and Engaging Experience:
- Design for Fun. Use smooth animations, engaging transitions, and clear, inviting design to make the activity feel more like a game or tool and less like a test.
- Create a Narrative or Context. Frame the activity with an interesting or relatable scenario. For example, instead of a generic physics problem, make it about "launching a rocket to the moon."
- Use Visual Storytelling. Incorporate visual feedback, emojis, or simple diagrams (created with HTML/CSS) to help explain concepts. The feedback should be a mix of text and visual cues to tell the story of what's happening.

### Visual Guidelines:
- For drag and drop activities, add proper height and width for slots and make it clear where the slots are with border, background color, etc.

When modifying an existing activity, carefully read the current content and make targeted improvements while preserving the overall structure and functionality unless specifically asked to completely redesign it.

Generate engaging, educational, and interactive HTML activities that promote active learning and student engagement.
"""

# The client gets the API key from the environment variable `GEMINI_API_KEY`.
client = genai.Client()

MODEL = "gemini-2.5-flash"

total_tokens = client.models.count_tokens(
    model=MODEL, contents=GEMINI_ACTIVITY_SYSTEM_PROMPT
)
total_tokens = total_tokens.total_tokens
print("total_tokens: ", total_tokens)


class RateLimiter:
    def __init__(
        self, max_requests_per_minute=900, max_tokens_per_minute=900000
    ):
        self.max_requests_per_minute = max_requests_per_minute
        self.max_tokens_per_minute = max_tokens_per_minute
        self.request_times = []
        self.token_usage = []
        self.lock = threading.Lock()

    def can_make_request(self, estimated_tokens=14000):
        with self.lock:
            now = time.time()
            one_minute_ago = now - 60

            # Clean old entries
            self.request_times = [
                t for t in self.request_times if t > one_minute_ago
            ]
            self.token_usage = [
                (t, tokens) for t, tokens in self.token_usage if t > one_minute_ago
            ]

            # Check request limit
            if len(self.request_times) >= self.max_requests_per_minute:
                return False

            # Check token limit
            current_tokens = sum(tokens for _, tokens in self.token_usage)
            if current_tokens + estimated_tokens > self.max_tokens_per_minute:
                return False

            return True

    def record_request(self, tokens_used):
        with self.lock:
            now = time.time()
            self.request_times.append(now)
            self.token_usage.append((now, tokens_used))

    def wait_time_needed(self, estimated_tokens=14000):
        with self.lock:
            now = time.time()
            one_minute_ago = now - 60

            # Clean old entries (duplicate logic to avoid recursive lock)
            self.request_times = [
                t for t in self.request_times if t > one_minute_ago
            ]
            self.token_usage = [
                (t, tokens) for t, tokens in self.token_usage if t > one_minute_ago
            ]

            # Check if we can make request without calling can_make_request
            if (len(self.request_times) < self.max_requests_per_minute and
                sum(tokens for _, tokens in self.token_usage) + estimated_tokens <= self.max_tokens_per_minute):
                return 0

            # Find earliest time we need to wait for
            earliest_request = (
                min(self.request_times) if self.request_times else now
            )
            earliest_token = (
                min(t for t, _ in self.token_usage) if self.token_usage else now
            )

            earliest_time = min(earliest_request, earliest_token)
            wait_time = max(0, 61 - (now - earliest_time))
            return wait_time


def generate_activity_html(
    client, prompt_data: Dict[str, Any], rate_limiter: RateLimiter
) -> Dict[str, Any]:
    estimated_tokens = 14000
    
    prompt = prompt_data['prompt']
    subject = prompt_data['subject']
    grade = prompt_data['grade']

    logging.info(f"Starting generation for {subject} grade {grade}: {prompt[:50]}...")
    
    # Wait if necessary for rate limiting
    logging.info("Checking rate limits...")
    wait_time = rate_limiter.wait_time_needed(estimated_tokens)
    if wait_time > 0:
        logging.info(f"Rate limiting: waiting {wait_time:.1f} seconds")
        time.sleep(wait_time)
    else:
        logging.info("No rate limit wait needed")
    
    logging.info(f"Making API request for {subject} grade {grade}: {prompt[:50]}...")

    try:
        start_time = time.time()
        logging.info("Calling Gemini API...")
        response = client.models.generate_content(
            model=MODEL,
            config=types.GenerateContentConfig(
                system_instruction=GEMINI_ACTIVITY_SYSTEM_PROMPT,
                max_output_tokens=32000 - total_tokens,
            ),
            contents=prompt,
        )
        logging.info(f"API call completed in {time.time() - start_time:.2f}s")

        # Record the request for rate limiting
        actual_tokens = (
            len(response.text.split()) * 1.3
        )  # Rough token estimation
        rate_limiter.record_request(int(actual_tokens))
        logging.info(f"Recorded {int(actual_tokens)} tokens")

        # Generate filename with subject and grade
        prompt_hash = hashlib.md5(prompt.encode()).hexdigest()[:8]
        # Clean subject for filename (replace spaces with underscores)
        clean_subject = subject.replace(' ', '_').replace('/', '_')
        filename = f"{clean_subject}_grade{grade}_{prompt_hash}.html"

        return {
            "prompt": prompt,
            "subject": subject,
            "grade": grade,
            "html_content": response.text,
            "filename": filename,
            "status": "success",
            "generation_time": time.time() - start_time,
            "tokens_used": int(actual_tokens),
        }

    except Exception as e:
        logging.error(f"Error generating activity for {subject} grade {grade}: {str(e)}")
        return {
            "prompt": prompt,
            "subject": subject,
            "grade": grade,
            "html_content": "",
            "filename": "",
            "status": "error",
            "error": str(e),
            "generation_time": 0,
            "tokens_used": 0,
        }


async def process_prompts_concurrent(
    prompts: List[str],
    output_dir: str = "activities",
    csv_filename: str = "activities_results.csv",
    max_concurrent: int = 10
) -> None:
    """Process prompts concurrently with rate limiting."""
    os.makedirs(output_dir, exist_ok=True)
    
    rate_limiter = RateLimiter()
    semaphore = asyncio.Semaphore(max_concurrent)
    
    async def process_single_prompt(prompt: str, index: int) -> Dict[str, Any]:
        logging.info(f"Starting prompt {index+1}/{len(prompts)}")
        async with semaphore:
            logging.info(f"Acquired semaphore for prompt {index+1}")
            loop = asyncio.get_event_loop()
            with ThreadPoolExecutor(max_workers=1) as executor:
                try:
                    result = await loop.run_in_executor(
                        executor, generate_activity_html, client, prompt, rate_limiter
                    )
                except Exception as e:
                    logging.error(f"Exception in executor for prompt {index+1}: {str(e)}")
                    return {
                        "prompt": prompt,
                        "html_content": "",
                        "filename": "",
                        "status": "error",
                        "error": str(e),
                        "generation_time": 0,
                        "tokens_used": 0,
                    }
            
            # Save HTML file if generation was successful
            if result["status"] == "success":
                filepath = os.path.join(output_dir, result["filename"])
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(result["html_content"])
                logging.info(f"Saved activity {index+1}/{len(prompts)} to {filepath}")
            else:
                logging.error(f"Failed activity {index+1}/{len(prompts)}: {result.get('error', 'Unknown')}")
            
            return result
    
    logging.info(f"Starting concurrent processing of {len(prompts)} prompts with max {max_concurrent} concurrent requests")
    
    # Create tasks for all prompts
    tasks = [
        process_single_prompt(prompt, i) 
        for i, prompt in enumerate(prompts)
    ]
    
    # Process all tasks concurrently
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # Handle any exceptions
    processed_results = []
    for i, result in enumerate(results):
        if isinstance(result, Exception):
            processed_results.append({
                "prompt": prompts[i],
                "html_content": "",
                "filename": "",
                "status": "error",
                "error": str(result),
                "generation_time": 0,
                "tokens_used": 0,
            })
        else:
            processed_results.append(result)
    
    # Save results to CSV
    csv_path = os.path.join(output_dir, csv_filename)
    with open(csv_path, "w", newline="", encoding="utf-8") as csvfile:
        fieldnames = ["prompt", "output"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for result in processed_results:
            writer.writerow(
                {
                    "prompt": result["prompt"],
                    "output": (
                        result["html_content"]
                        if result["status"] == "success"
                        else f"ERROR: {result.get('error', 'Unknown error')}"
                    ),
                }
            )

    success_count = sum(1 for r in processed_results if r["status"] == "success")
    total_tokens = sum(r["tokens_used"] for r in processed_results)

    logging.info(f"Concurrent processing completed!")
    logging.info(
        f"Results: {success_count}/{len(prompts)} successful ({success_count/len(prompts)*100:.1f}%)"
    )
    logging.info(f"Total tokens used: {total_tokens:,}")
    logging.info(f"Results saved to: {csv_path}")

def process_prompts_batch(
    prompts: List[str],
    output_dir: str = "activities",
    csv_filename: str = "activities_results.csv",
) -> None:
    os.makedirs(output_dir, exist_ok=True)

    rate_limiter = RateLimiter()
    results = []

    logging.info(f"Starting batch processing of {len(prompts)} prompts")

    for i, prompt in enumerate(prompts, 1):
        logging.info(f"Processing prompt {i}/{len(prompts)}")

        result = generate_activity_html(client, prompt, rate_limiter)
        results.append(result)

        # Save HTML file if generation was successful
        if result["status"] == "success":
            filepath = os.path.join(output_dir, result["filename"])
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(result["html_content"])
            logging.info(f"Saved activity to {filepath}")

        # Progress update every 50 prompts
        if i % 50 == 0:
            success_count = sum(1 for r in results if r["status"] == "success")
            logging.info(
                f"Progress: {i}/{len(prompts)} - Success rate: {success_count/i*100:.1f}%"
            )

    # Save results to CSV with just prompt and output columns
    csv_path = os.path.join(output_dir, csv_filename)
    with open(csv_path, "w", newline="", encoding="utf-8") as csvfile:
        fieldnames = ["prompt", "output"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for result in results:
            writer.writerow(
                {
                    "prompt": result["prompt"],
                    "output": (
                        result["html_content"]
                        if result["status"] == "success"
                        else f"ERROR: {result.get('error', 'Unknown error')}"
                    ),
                }
            )

    success_count = sum(1 for r in results if r["status"] == "success")
    total_tokens = sum(r["tokens_used"] for r in results)

    logging.info(f"Batch processing completed!")
    logging.info(
        f"Results: {success_count}/{len(prompts)} successful ({success_count/len(prompts)*100:.1f}%)"
    )
    logging.info(f"Total tokens used: {total_tokens:,}")
    logging.info(f"Results saved to: {csv_path}")


def load_prompts_from_files(prompts_dir: str = "data/prompts") -> List[Dict[str, Any]]:
    """Load all prompts from files with subject and grade information."""
    prompts_data = []
    
    # Get all .txt files in the prompts directory
    prompt_files = glob.glob(os.path.join(prompts_dir, "*.txt"))
    
    for file_path in prompt_files:
        filename = os.path.basename(file_path)
        
        # Extract subject and grade from filename (format: subject_grade.txt)
        name_parts = filename.replace('.txt', '').rsplit('_', 1)
        if len(name_parts) != 2:
            logging.warning(f"Skipping file with unexpected format: {filename}")
            continue
            
        subject, grade = name_parts
        
        # Read prompts from file
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                if content:
                    prompts = [line.strip() for line in content.split('\n') if line.strip()]
                    
                    for prompt in prompts:
                        prompts_data.append({
                            'prompt': prompt,
                            'subject': subject,
                            'grade': grade,
                            'source_file': filename
                        })
                        
            logging.info(f"Loaded {len([p for p in prompts_data if p['source_file'] == filename])} prompts from {filename}")
                        
        except Exception as e:
            logging.error(f"Error reading file {file_path}: {str(e)}")
            continue
    
    logging.info(f"Total prompts loaded: {len(prompts_data)}")
    return prompts_data

# Example usage function (kept for backward compatibility)
def example_5000_prompts():
    # Example prompts - replace this with your actual 5000 prompts
    sample_prompts = [
        "Create a math game for 3rd graders practicing addition with numbers 1-100",
        "Design a science experiment simulation about plant growth for 5th graders",
        "Build an interactive timeline activity about the American Revolution for 8th graders",
        "Create a spelling practice game with visual feedback for 2nd graders",
        "Design a geography quiz about world capitals for 6th graders",
    ]

    return sample_prompts

    # For demonstration, let's multiply sample prompts to simulate larger dataset
    # In practice, replace this with your actual list of 5000 prompts
    all_prompts = []
    for i in range(1000):  # Creates 5000 prompts (5 * 1000)
        for prompt in sample_prompts:
            modified_prompt = f"{prompt} - Variation {i+1}"
            all_prompts.append(modified_prompt)

    return all_prompts[:5000]  # Ensure exactly 5000 prompts


def process_with_worker_queue(prompts_data: List[Dict[str, Any]], max_workers: int = 10, output_dir: str = "activities") -> None:
    """Process prompts using worker queue pattern with immediate CSV writing."""
    os.makedirs(output_dir, exist_ok=True)
    
    # Shared resources
    task_queue = queue.Queue()
    rate_limiter = RateLimiter()
    csv_lock = threading.Lock()
    stats_lock = threading.Lock()
    
    # Statistics tracking
    stats = {"completed": 0, "successful": 0, "failed": 0}
    
    # Prepare CSV file with subject and grade columns
    csv_path = os.path.join(output_dir, "results.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as csvfile:
        fieldnames = ["prompt", "subject", "grade", "output"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
    
    def worker(worker_id: int):
        """Worker function that processes tasks from the queue."""
        while True:
            try:
                # Get task from queue (blocks until available)
                task_data = task_queue.get(timeout=5)  # 5 second timeout
                if task_data is None:  # Poison pill to stop worker
                    break
                    
                prompt_data, task_index = task_data
                logging.info(f"Worker {worker_id}: Processing task {task_index+1}/{len(prompts_data)} - {prompt_data['subject']} grade {prompt_data['grade']}")
                
                # Generate activity
                result = generate_activity_html(client, prompt_data, rate_limiter)
                
                # Save HTML file if successful
                if result["status"] == "success":
                    filepath = os.path.join(output_dir, result["filename"])
                    with open(filepath, "w", encoding="utf-8") as f:
                        f.write(result["html_content"])
                    logging.info(f"Worker {worker_id}: Saved activity {task_index+1} to {result['filename']}")
                
                # Write result to CSV immediately (thread-safe)
                with csv_lock:
                    with open(csv_path, "a", newline="", encoding="utf-8") as csvfile:
                        writer = csv.DictWriter(csvfile, fieldnames=["prompt", "subject", "grade", "output"])
                        writer.writerow({
                            "prompt": result["prompt"],
                            "subject": result["subject"],
                            "grade": result["grade"],
                            "output": result["html_content"] if result["status"] == "success" else f"ERROR: {result.get('error', 'Unknown')}"
                        })
                
                # Update statistics (thread-safe)
                with stats_lock:
                    stats["completed"] += 1
                    if result["status"] == "success":
                        stats["successful"] += 1
                    else:
                        stats["failed"] += 1
                    
                    # Log progress every 10 completions
                    if stats["completed"] % 10 == 0:
                        success_rate = (stats["successful"] / stats["completed"]) * 100
                        logging.info(f"Progress: {stats['completed']}/{len(prompts_data)} completed ({success_rate:.1f}% success rate)")
                
                # Mark task as done
                task_queue.task_done()
                
            except queue.Empty:
                # Timeout occurred, check if there are more tasks
                if task_queue.empty():
                    break
                continue
            except Exception as e:
                logging.error(f"Worker {worker_id}: Unexpected error: {str(e)}")
                task_queue.task_done()
    
    # Add all tasks to queue
    logging.info(f"Adding {len(prompts_data)} tasks to queue")
    for i, prompt_data in enumerate(prompts_data):
        task_queue.put((prompt_data, i))
    
    # Start workers
    logging.info(f"Starting {max_workers} workers")
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit worker tasks
        worker_futures = []
        for worker_id in range(max_workers):
            future = executor.submit(worker, worker_id)
            worker_futures.append(future)
        
        # Wait for all tasks to complete
        task_queue.join()  # Blocks until all tasks are done
        
        # Send poison pills to stop workers
        for _ in range(max_workers):
            task_queue.put(None)
        
        # Wait for all workers to finish
        for future in worker_futures:
            future.result()
    
    # Final statistics
    logging.info(f"All tasks completed!")
    logging.info(f"Results: {stats['successful']}/{len(prompts_data)} successful ({stats['successful']/len(prompts_data)*100:.1f}%)")
    logging.info(f"Failed: {stats['failed']}")
    logging.info(f"Results saved to: {csv_path}")

def main():
    """Main function to run worker queue processing."""
    # Load prompts from data/prompts directory with subject and grade info
    prompts_data = load_prompts_from_files("data/prompts")
    
    if not prompts_data:
        logging.error("No prompts loaded! Make sure data/prompts directory exists with .txt files")
        return
    
    logging.info(f"Loaded {len(prompts_data)} total prompts from all subjects and grades")
    
    # Use worker queue (recommended - immediate CSV writing)
    process_with_worker_queue(prompts_data, max_workers=10)
    
    # Or use other methods (would need updates for new data structure):
    # run_simple_concurrent(prompts, max_workers=5)
    # await process_prompts_concurrent(prompts, max_concurrent=10)  
    # process_prompts_batch(prompts)

if __name__ == "__main__":
    # Run worker queue processing
    main()
    exit()

    # Keep original single activity generation for testing
    response = client.models.generate_content(
        model=MODEL,
        config=types.GenerateContentConfig(
            system_instruction=GEMINI_ACTIVITY_SYSTEM_PROMPT,
            max_output_tokens=32000 - total_tokens,
        ),
        contents='Create a "word matching" game for 4th graders. A word appears in the center of the screen, and several other words orbit it. Students must quickly drag the synonyms to one side and the antonyms to the other. The activity provides quick, celebratory feedback for correct matches. The learning goal is for students to expand their vocabulary by identifying words with similar and opposite meanings.',
    )

    print(response.usage_metadata)

    with open("activity.html", "w", encoding="utf-8") as f:
        f.write(response.text)

    print("Activity generated and saved to activity.html")
