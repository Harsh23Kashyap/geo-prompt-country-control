# Gap

## Demonstrated

Buettner, Malakouti, Li and Kovashka (CVPR 2024) show that adding the image's country to CLIP text prompts, either as a name ("in Burundi") or as GPT-3 descriptors of what the object looks like in that country, raises zero-shot top-1 balanced accuracy on DollarStreet. The data is their 23,114-image, 95-class filtered DollarStreet set. For RN50, Total rises from 45.7 (default prompt) to 49.1 (CountryInPrompt+LLM), and Africa from 38.0 to 43.0 (Table 1). Gains for ViT-B/32 are smaller (51.7 to 52.8 Total). The setting assumes the image's country is known at test time, and the descriptors were generated once by GPT-3 davinci-003 and not checked for accuracy.

## Reproducible here

- The four zero-shot rows of Table 1 (default, CountryInPrompt, CountryLLM, CountryInPrompt+LLM) for RN50, using the released descriptor prompt files, the public 3,616-image DollarStreet test subset (2,748 single-label images in the 95 classes) and OpenAI CLIP weights in safetensors form. Inference only, on CPU.
- Not reproducible here: the GeneralLLM row (its descriptors are not released), the 23,114-image set (only the test subset is public), and the few-shot soft-prompt results (training, out of the time box).

## Weakness

The paper compares country-aware prompts to a single default prompt and to GeneralLLM, but it never runs the control that holds the prompt format and descriptor count fixed while removing the correct country. CountryInPrompt+LLM averages about 8 descriptor prompts per class, against 1 prompt for the default. Prompt ensembling alone is known to raise CLIP accuracy, so part or all of the gain could come from averaging more text rather than from knowledge about the right country. The paper's own error analysis (attribute over-attention, 15 of 63 countries that drop in Supplement Fig. 7) leaves this open.

## Prior work

- Menon and Vondrick (ICLR 2023, "Visual classification via description from large language models") is the GeneralLLM baseline; it shows class descriptors help, without geography.
- Radford et al. (CLIP, 2021) report gains from ensembling 80 prompt templates on ImageNet, which is the confound named above.
- I did not search for later work that runs a shuffled-country control (quick depth). Within the paper, no table or figure uses descriptors from a wrong country.

## Outcomes

- Useful: correct-country descriptors beat descriptors from a fixed wrong country by a margin whose 95% CI excludes 0 on the evaluation cohort. That supports country knowledge as the mechanism.
- Tie: the difference falls inside the equivalence margin of 1.0 point, which says the gain over the default prompt is mostly an ensembling effect.
- Failure of the probe: the baseline ordering (CountryInPrompt+LLM above default) does not appear on our subset, or the cohort cannot resolve the stated margin. Either is reported as is.
