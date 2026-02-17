import torch
from transformers import AutoProcessor, Pix2StructForConditionalGeneration

MODEL_ID = "google/deplot"

processor = None
model = None

def load_model():
    global processor, model
    if processor is None or model is None:
        processor = AutoProcessor.from_pretrained(MODEL_ID)
        model = Pix2StructForConditionalGeneration.from_pretrained(MODEL_ID)
        model.eval()
    return processor, model

def extract_table_from_chart(pil_image):
    processor, model = load_model()

    question = (
    "Extract the data as a table ONLY. "
    "Return exactly two columns: Time | Value. "
    "Do not include title or extra text."
)

    inputs = processor(images=pil_image, text=question, return_tensors="pt")

    with torch.no_grad():
        outputs = model.generate(**inputs, max_new_tokens=512)

    table_text = processor.decode(outputs[0], skip_special_tokens=True)
    return table_text
