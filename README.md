# Microsoft Certification Exam Simulator

This is a simple simulator for any Microsoft Certification exam. It provides a set of questions and answers to help you prepare for the exam.

## Knowledge

This tool uses the [Microsoft Learn Catalog API](https://learn.microsoft.com/en-us/training/support/catalog-api) and an AI language model to generate realistic exam questions based on the content of the Microsoft Learn Catalog. The questions are designed to mimic the format and style of the actual exam, providing you with a valuable practice experience. The questions are categorized by topic, allowing you to focus on specific areas of the exam.

## Requirements

- Python 3.x - to run the script
- uv - for managing dependencies and running the script
- Kimi-K2.6 API Key - for generating realistic exam questions

## Features

- Realistic exam questions - to help you get familiar with the format and content of the actual exam
- Questions categorized by topic - to allow you to focus on specific areas of the exam
- Multiple choice answers - to help you practice selecting the correct answer
- Questions always different<sup>*</sup> - to ensure that you get a new experience every time you take the exam

## Usage

To use the simulator, simply run the script and follow the prompts. You will be presented with a series of questions, and you can select your answer from the multiple choice options. At the end of the exam, you will receive your score and feedback on your performance.

### Steps

1. Clone the repository and navigate to the project directory
2. Install the required dependencies using `uv sync`
3. Run the script using `uv run main.py`
4. Select the exam you want to practice for
5. Answer the questions presented to you
6. Receive your score and feedback