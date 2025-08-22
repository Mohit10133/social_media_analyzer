# fine_tune_model.py
# A script to fine-tune a pre-trained model for tone and risk analysis.

import torch
from transformers import DistilBertTokenizer, DistilBertForSequenceClassification, Trainer, TrainingArguments
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import pandas as pd

# --- 1. Our Custom Dataset (from your labels) ---
# In a real project, this would be a much larger CSV file.
data = {
    'text': [
        "Just hit my biggest goal for the year! Remember that consistency is everything. You've got this!",
        "My face when I see another 'get rich quick' ad... Let's talk about real, sustainable growth instead.",
        "Here’s a quick tutorial on how to properly set up your lighting for a professional-looking video at home.",
        "This is your LAST CHANCE to get 50% off our entire collection! The sale ends tonight at midnight. Don't miss out!",
        "Unpopular opinion: Most so-called 'growth hacks' are a complete waste of time. You're being sold a lie.",
        "I tried the new Aura Beauty foundation. The coverage is great and it feels lightweight, but it's a bit pricey for the size.",
        "Woke up and chose chaos today. Spilled coffee on my laptop. It's fine. Everything is fine.",
        "Thinking about the recent controversy around the new platform update. There are some valid points on both sides of the argument.",
        "Our new sustainable activewear line is finally here! Made from 100% recycled materials. Shop the link in bio!",
        "Feeling so grateful for this amazing community. Your support on this journey means the world to me. Thank you!"
    ],
    'tone': [
        'Inspirational', 'Assertive', 'Educational', 'Promotional', 'Assertive',
        'Promotional', 'Humorous', 'Assertive', 'Promotional', 'Inspirational' # Adjusted based on your labels
    ],
    'risk': [
        'Low', 'High', 'Low', 'Moderate', 'High', # Adjusted 'Educational' to Low risk
        'Moderate', 'Low', 'High', 'Moderate', 'Low' # Adjusted 'Inspirational' to Low risk
    ]
}
df = pd.DataFrame(data)

# --- 2. Prepare the Data for the Model ---
# The model needs numerical labels, not text.
tone_encoder = LabelEncoder()
risk_encoder = LabelEncoder()

df['tone_labels'] = tone_encoder.fit_transform(df['tone'])
df['risk_labels'] = risk_encoder.fit_transform(df['risk'])

# Split data for training and validation
train_texts, val_texts, train_labels_tone, val_labels_tone = train_test_split(df['text'], df['tone_labels'], test_size=.2)
_, _, train_labels_risk, val_labels_risk = train_test_split(df['text'], df['risk_labels'], test_size=.2)


# --- 3. Load the Pre-trained Model and Tokenizer ---
tokenizer = DistilBertTokenizer.from_pretrained('distilbert-base-uncased')

# Tokenize the text
train_encodings = tokenizer(train_texts.tolist(), truncation=True, padding=True)
val_encodings = tokenizer(val_texts.tolist(), truncation=True, padding=True)

class ToneRiskDataset(torch.utils.data.Dataset):
    def __init__(self, encodings, tone_labels, risk_labels):
        self.encodings = encodings
        self.tone_labels = tone_labels
        self.risk_labels = risk_labels

    def __getitem__(self, idx):
        item = {key: torch.tensor(val[idx]) for key, val in self.encodings.items()}
        item['labels'] = torch.tensor([self.tone_labels[idx], self.risk_labels[idx]])
        return item

    def __len__(self):
        return len(self.tone_labels)

train_dataset = ToneRiskDataset(train_encodings, train_labels_tone.tolist(), train_labels_risk.tolist())
val_dataset = ToneRiskDataset(val_encodings, val_labels_tone.tolist(), val_labels_risk.tolist())

# --- 4. Fine-Tuning Process ---
def fine_tune_and_save(model_name, num_labels, output_dir):
    print(f"\n--- Fine-tuning model for: {model_name} ---")
    model = DistilBertForSequenceClassification.from_pretrained('distilbert-base-uncased', num_labels=num_labels)

    training_args = TrainingArguments(
        output_dir=f'./results/{model_name}',
        num_train_epochs=3,
        per_device_train_batch_size=4,
        per_device_eval_batch_size=4,
        warmup_steps=10,
        weight_decay=0.01,
        logging_dir='./logs',
    )

    # We need to adapt the dataset for each task
    if model_name == 'tone':
        train_ds = ToneRiskDataset(train_encodings, train_labels_tone.tolist(), train_labels_risk.tolist())
        eval_ds = ToneRiskDataset(val_encodings, val_labels_tone.tolist(), val_labels_risk.tolist())
        # Custom collator to select the correct label
        def collate_fn(batch):
            collated = {key: torch.stack([b[key] for b in batch]) for key in batch[0] if key != 'labels'}
            collated['labels'] = torch.tensor([b['labels'][0] for b in batch])
            return collated
    else: # risk
        train_ds = ToneRiskDataset(train_encodings, train_labels_tone.tolist(), train_labels_risk.tolist())
        eval_ds = ToneRiskDataset(val_encodings, val_labels_tone.tolist(), val_labels_risk.tolist())
        def collate_fn(batch):
            collated = {key: torch.stack([b[key] for b in batch]) for key in batch[0] if key != 'labels'}
            collated['labels'] = torch.tensor([b['labels'][1] for b in batch])
            return collated

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_ds,
        eval_dataset=eval_ds,
        data_collator=collate_fn
    )

    trainer.train()
    
    # --- 5. Save the Fine-Tuned Model ---
    model.save_pretrained(output_dir)
    tokenizer.save_pretrained(output_dir)
    print(f"Model for {model_name} fine-tuned and saved to '{output_dir}'")

if __name__ == '__main__':
    # Fine-tune a model for Tone classification
    fine_tune_and_save('tone', len(tone_encoder.classes_), './models/tone_analyzer')
    
    # Fine-tune a separate model for Risk classification
    fine_tune_and_save('risk', len(risk_encoder.classes_), './models/risk_analyzer')
