# fine_tune_vision_model.py
# A script to fine-tune a text-generation model on our custom image description -> caption dataset.

import pandas as pd
import random
from sklearn.model_selection import train_test_split
from transformers import T5ForConditionalGeneration, T5Tokenizer, Trainer, TrainingArguments
import torch

# --- 1. Programmatic Dataset Generation (400 Diverse Examples) ---
def generate_diverse_dataset():
    """Generates a diverse dataset of descriptions and captions programmatically."""
    data = {"description": [], "caption": []}
    
    # Define templates and pools of words for different categories
    templates = {
        "Coffee": {
            "descriptions": [
                "A close-up of a person holding a steaming {mug_type} of {coffee_type}, with latte art in the shape of a {art_shape}.",
                "A minimalist shot of a {coffee_type} on a {surface} next to a {object}."
            ],
            "captions": [
                "Starting the day with a little bit of love. ☕️ What's fueling your morning? #{coffee_type}Lover #MorningRitual",
                "Quiet moments and a perfect cup. #CoffeeTime #Hygge"
            ],
            "vars": {
                "mug_type": ["ceramic mug", "glass cup", "takeaway cup"],
                "coffee_type": ["latte", "cappuccino", "flat white"],
                "art_shape": ["heart", "leaf", "swan"],
                "surface": ["marble table", "wooden desk", "linen cloth"],
                "object": ["book", "pair of glasses", "croissant"]
            }
        },
        "Travel": {
            "descriptions": [
                "A woman in a {color} dress stands on a {location} overlooking a dramatic, {weather} ocean coastline at {time_of_day}.",
                "A flat lay of a passport, a pair of sunglasses, a {item}, and a map spread out on a {surface}."
            ],
            "captions": [
                "Embracing the elements. Sometimes the most beautiful moments are the most dramatic. #ExploreMore #{location}Adventures",
                "New adventures on the horizon. Where to next? ✈️ #TravelGram #Wanderlust"
            ],
            "vars": {
                "color": ["bright red", "flowing white", "yellow"],
                "location": ["cliff", "rocky outcrop", "sandy dune"],
                "weather": ["stormy", "misty", "sunny"],
                "time_of_day": ["sunset", "sunrise", "golden hour"],
                "item": ["camera", "journal", "compass"],
                "surface": ["wooden table", "hotel bed", "cafe counter"]
            }
        },
        "Pets": {
            "descriptions": [
                "A {breed} puppy is tangled in colorful {decoration}, looking at the camera with a {expression} expression.",
                "A fluffy {pet_type} is sleeping peacefully in a sunbeam on a {furniture}."
            ],
            "captions": [
                "I think someone's been 'helping' with the decorations... Send help (and treats). 😂 #DogLife #HolidaySpirit",
                "The official mascot of lazy Sundays. ☀️ #CatNap #PetLove"
            ],
            "vars": {
                "breed": ["golden retriever", "french bulldog", "beagle"],
                "decoration": ["Christmas lights", "party streamers", "ball of yarn"],
                "expression": ["guilty", "confused", "playful"],
                "pet_type": ["ginger cat", "Siberian husky", "Persian cat"],
                "furniture": ["plush armchair", "windowsill", "cozy rug"]
            }
        }
    }

    # Generate 400 examples
    for _ in range(400):
        category = random.choice(list(templates.keys()))
        template = templates[category]
        
        desc_template = random.choice(template["descriptions"])
        caption_template = random.choice(template["captions"])
        
        # Populate the templates with random variables
        desc = desc_template.format(**{k: random.choice(v) for k, v in template["vars"].items()})
        caption = caption_template.format(**{k: random.choice(v) for k, v in template["vars"].items()})

        data["description"].append(desc)
        data["caption"].append(caption)
        
    return pd.DataFrame(data)

df = generate_diverse_dataset()

# --- 2. Prepare the Data for the Model ---
train_df, val_df = train_test_split(df, test_size=0.1)

tokenizer = T5Tokenizer.from_pretrained('t5-small')
model = T5ForConditionalGeneration.from_pretrained('t5-small')

class CaptionDataset(torch.utils.data.Dataset):
    def __init__(self, tokenizer, data):
        self.tokenizer = tokenizer
        self.data = data

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        item = self.data.iloc[idx]
        input_text = "caption this image: " + item['description']
        target_text = item['caption']

        source = self.tokenizer.batch_encode_plus([input_text], max_length=128, padding='max_length', truncation=True, return_tensors="pt")
        target = self.tokenizer.batch_encode_plus([target_text], max_length=64, padding='max_length', truncation=True, return_tensors="pt")

        return {
            "input_ids": source.input_ids.flatten(),
            "attention_mask": source.attention_mask.flatten(),
            "labels": target.input_ids.flatten()
        }

train_dataset = CaptionDataset(tokenizer, train_df)
val_dataset = CaptionDataset(tokenizer, val_df)


# --- 3. Fine-Tuning Process ---
print("\n--- Starting the fine-tuning process for the AI Vision Studio model ---")

training_args = TrainingArguments(
    output_dir='./models/vision_studio_captioner',
    num_train_epochs=3,
    per_device_train_batch_size=8,
    per_device_eval_batch_size=8,
    warmup_steps=100,
    weight_decay=0.01,
    logging_dir='./logs',
    logging_steps=10,
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=val_dataset
)

trainer.train()

# --- 4. Save the Fine-Tuned Model ---
output_dir = './models/vision_studio_captioner'
model.save_pretrained(output_dir)
tokenizer.save_pretrained(output_dir)
print(f"\nModel fine-tuned and saved to '{output_dir}'")
