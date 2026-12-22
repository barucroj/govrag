# Artificial Intelligence: Concepts, History, Technologies and Governance

**Document type:** Educational reference, written for the GovRAG project
**Version:** 1.0
**Written:** 22 December 2026
**Note:** This is background reading. It is not a law, a standard or a company policy.

---

## 1. What artificial intelligence is

**1.1 Definition.** Artificial intelligence (AI) is the field of building computer systems that perform tasks we normally associate with human intelligence, such as understanding language, recognizing images, learning from experience, planning and making decisions. The term covers both the scientific field and the systems it produces.

**1.2 No single definition.** Experts do not agree on one definition of AI. Some define it by behavior (the system acts as if it were intelligent), some by method (the system learns or reasons), and laws tend to define it by function: a machine-based system that infers from its inputs how to generate outputs such as predictions, content, recommendations or decisions.

**1.3 Narrow AI.** Every AI system in use today is usually described as narrow AI: it is good at a limited range of tasks. A chess engine cannot drive a car. Large language models blur this line because one model can handle many language tasks, but they still fail in ways a person would not.

**1.4 Artificial general intelligence.** Artificial general intelligence (AGI) means a system that could match human ability across most intellectual tasks. There is no agreed test for AGI and no consensus on when, or whether, it will be reached.

**1.5 The AI effect.** Once a problem is solved, people often stop calling the solution AI. Route planning, spam filters and optical character recognition were all once research problems in AI and are now seen as ordinary software. This pattern is known as the AI effect.

---

## 2. How the main terms relate

**2.1 AI, machine learning and deep learning.** These terms are nested. AI is the widest. Machine learning is the part of AI in which systems learn patterns from data instead of following hand-written rules. Deep learning is the part of machine learning that uses neural networks with many layers. Large language models are one product of deep learning.

**2.2 Symbolic AI.** Symbolic AI represents knowledge as explicit symbols and rules, for example "if the patient has a fever and a stiff neck, consider meningitis". It is easy to inspect and explain, but it is brittle: someone must write every rule, and the system fails when reality does not match them.

**2.3 Training and inference.** Training is the phase in which a model adjusts its internal numbers, called parameters or weights, to fit data. Inference is the phase in which the finished model is used to produce an output. Training a large model is expensive and happens rarely. Inference is cheaper per use but happens constantly.

**2.4 Generative and discriminative models.** A discriminative model separates or labels things, for example deciding whether an email is spam. A generative model produces new content, such as text, images, audio or code, that resembles its training data.

---

## 3. How machines learn

**3.1 Supervised learning.** In supervised learning the model studies examples that already have the correct answer, called labels. It is used to classify images, predict prices and detect fraud. Its main cost is obtaining enough good labels.

**3.2 Unsupervised learning.** In unsupervised learning the data has no labels and the model looks for structure by itself, for example by grouping similar customers or flagging unusual transactions.

**3.3 Self-supervised learning.** In self-supervised learning the data provides its own answers. A language model hides or withholds a word and tries to predict it. Because no person has to label anything, the model can learn from enormous amounts of text. This idea made large language models possible.

**3.4 Reinforcement learning.** In reinforcement learning an agent acts in an environment and receives rewards or penalties. Over many attempts it learns a strategy that earns more reward. It has been used for board games, robotics and the tuning of chat assistants.

**3.5 Neural networks.** An artificial neural network is a set of simple units arranged in layers. Each unit combines its inputs using weights and passes the result forward. The network learns by measuring its error and adjusting the weights to reduce it, a procedure called backpropagation combined with gradient descent.

**3.6 Overfitting.** A model overfits when it memorizes its training examples instead of learning the general pattern. It then performs very well on known data and badly on new data. For this reason a model must always be tested on data that it did not see during training.

---

## 4. Early ideas, 1943 to 1955

**4.1 The artificial neuron.** In 1943 Warren McCulloch and Walter Pitts published a mathematical model of a neuron. They showed that networks of very simple on-off units could compute logical functions. It is considered the starting point of neural networks.

**4.2 Alan Turing and the imitation game.** In 1950 Alan Turing published "Computing Machinery and Intelligence", which opens with the question "Can machines think?". He proposed replacing it with a practical test, the imitation game, now called the Turing test: if a person exchanging written messages cannot reliably tell the machine from a human, the machine passes.

---

## 5. Birth and early optimism, 1956 to 1973

**5.1 The Dartmouth workshop.** The field got its name from a summer workshop held at Dartmouth College in 1956. The proposal, written in 1955 by John McCarthy, Marvin Minsky, Nathaniel Rochester and Claude Shannon, introduced the term "artificial intelligence". The workshop is generally treated as the birth of AI as a discipline.

**5.2 The Logic Theorist.** Around the same time Allen Newell, Herbert Simon and Cliff Shaw created the Logic Theorist, a program that proved theorems from Principia Mathematica. It is often called the first AI program.

**5.3 The perceptron.** In the late 1950s Frank Rosenblatt developed the perceptron, a simple neural network that could learn to classify patterns from examples. The press announced it with great excitement and expectations rose far beyond what it could do.

**5.4 Learning to play checkers.** Arthur Samuel wrote a checkers program that improved by playing, and in 1959 he popularized the term "machine learning".

**5.5 ELIZA, the first chatbot.** In 1966 Joseph Weizenbaum of MIT presented ELIZA, a program that imitated a psychotherapist by turning the user's sentences into questions. It understood nothing, yet some users attributed feelings to it. The tendency to read human understanding into a machine is still called the ELIZA effect.

**5.6 Limits of the perceptron.** In 1969 Marvin Minsky and Seymour Papert published the book Perceptrons, which proved that a single-layer perceptron cannot solve some simple problems, such as the exclusive-or function (XOR). Interest and funding for neural networks dropped for years.

---

## 6. Winters and expert systems, 1973 to 1993

**6.1 What an AI winter is.** An AI winter is a period in which disappointment follows exaggerated promises, and funding, companies and interest collapse. Two are usually recognized: one from about 1974 to 1980 and another from about 1987 to 1993.

**6.2 The first winter.** In 1973 the Lighthill report, commissioned in the United Kingdom, concluded that AI had not delivered on its promises. Funding was cut in the United Kingdom and also reduced in the United States. Computers of the time were too slow and had too little memory for real problems.

**6.3 Expert systems.** In the 1970s and 1980s AI recovered through expert systems, which captured the knowledge of specialists as rules. MYCIN, developed at Stanford, recommended treatments for bacterial infections using several hundred rules. XCON configured computer orders for Digital Equipment Corporation and saved the company millions of dollars a year.

**6.4 The second winter.** Expert systems turned out to be costly to maintain and failed outside their narrow domain. The market for specialized Lisp machines collapsed in 1987, and Japan's ambitious Fifth Generation project, started in 1982, did not reach its main goals. Funding fell again.

**6.5 Backpropagation returns.** In 1986 David Rumelhart, Geoffrey Hinton and Ronald Williams showed that backpropagation could train networks with hidden layers. This answered the main criticism made in 1969, although computers and data sets were still too small to exploit it fully.

---

## 7. Statistics, data and games, 1993 to 2011

**7.1 From rules to data.** In the 1990s researchers moved from hand-written rules to statistical methods that learned from data. Speech recognition, machine translation and spam filtering improved because of probability models and larger data sets, not because of better rules.

**7.2 Deep Blue.** In May 1997 IBM's Deep Blue defeated the world chess champion Garry Kasparov in a six-game match. It relied mainly on searching a huge number of positions with specialized hardware and did not learn the way modern systems do.

**7.3 Networks with memory and vision.** In 1997 Sepp Hochreiter and Jürgen Schmidhuber introduced the long short-term memory network (LSTM), which could remember information across long sequences. In 1998 Yann LeCun and colleagues described LeNet-5, a convolutional network that read handwritten digits.

**7.4 ImageNet.** In 2009 a team led by Fei-Fei Li presented ImageNet, a collection of millions of labeled images. Its annual competition, started in 2010, gave researchers a common way to measure progress in computer vision.

**7.5 Watson.** In 2011 IBM's Watson won the television quiz show Jeopardy! against two of its best human champions, combining search, language processing and many scoring methods.

---

## 8. The deep learning revolution, 2012 to 2017

**8.1 AlexNet.** In 2012 AlexNet, built by Alex Krizhevsky, Ilya Sutskever and Geoffrey Hinton, won the ImageNet competition with a top-5 error of about 15 percent, while the next best entry was at about 26 percent. This result convinced much of the field that deep learning worked.

**8.2 Why it happened then.** Three things came together: large labeled data sets, graphics processing units (GPUs) that could train networks many times faster, and better training techniques. The central ideas were decades old. What changed was the scale at which they could be applied.

**8.3 Words as vectors.** In 2013 word2vec, developed at Google, learned to represent words as lists of numbers so that words with similar meaning are close together. These representations are called embeddings, and they are the basis of semantic search.

**8.4 Generative adversarial networks.** In 2014 Ian Goodfellow and colleagues introduced generative adversarial networks (GANs), in which one network creates images and another tries to detect the fakes. They produced the first convincing synthetic faces and raised early concern about deepfakes.

**8.5 AlphaGo.** In March 2016 DeepMind's AlphaGo defeated Lee Sedol, one of the strongest Go players in the world, by four games to one. Go has far too many positions for brute-force search, so AlphaGo combined deep neural networks, reinforcement learning and tree search.

---

## 9. The transformer and large language models, 2017 to today

**9.1 The transformer.** In 2017 researchers at Google published "Attention Is All You Need", which introduced the transformer. Earlier networks read text one word after another. The transformer uses a mechanism called attention to compare all the words of a passage with each other at once, so it handles long context better and trains efficiently on many GPUs. Nearly all modern language models descend from it.

**9.2 What a large language model is.** A large language model (LLM) is a neural network, usually a transformer, trained on very large amounts of text to predict the next token. A token is a word or a piece of a word. By learning to predict text well, the model also picks up grammar, facts, writing styles and some ability to reason.

**9.3 BERT and the first GPT models.** In 2018 Google released BERT, designed to understand text, and OpenAI released the first GPT, designed to generate it. GPT-2 followed in 2019 with 1.5 billion parameters. OpenAI first withheld the full version because of concern about misuse, which opened a public debate on responsible release.

**9.4 GPT-3 and few-shot learning.** In 2020 GPT-3, with 175 billion parameters, showed that a large model could perform new tasks from a few examples written in the prompt, without being retrained. This made prompting a practical way to program a model.

**9.5 Scaling laws.** Research published in 2020 found that performance improves in a predictable way as models, data and computing power grow. In 2022 the Chinchilla study from DeepMind showed that many large models had been trained on too little data for their size, and that model size and data should grow together.

**9.6 Learning from human feedback.** A model that only predicts text does not necessarily follow instructions. Reinforcement learning from human feedback (RLHF) uses people's preferences between answers to make the model more helpful and less harmful. OpenAI described this approach for InstructGPT in 2022.

**9.7 ChatGPT.** OpenAI launched ChatGPT on 30 November 2022. It put a language model behind a simple chat window and is estimated to have reached 100 million users in about two months. It moved AI from a specialist subject to a daily topic for companies, schools and governments.

**9.8 Many models, open and closed.** From 2023 the field widened quickly. GPT-4, Claude and Gemini were offered as services, while families such as Llama, Mistral, Qwen and Gemma published their weights so that anyone could run them. Small open-weight models can now run on a laptop, which allows private use without sending data to a provider.

**9.9 Multimodal and reasoning models.** Newer models accept images and audio as well as text. Since late 2024, reasoning models have been trained to work through intermediate steps before answering, which improves results in mathematics and programming at the price of more time and computing.

**9.10 AI agents.** An AI agent is a system in which a model does more than answer: it plans steps, calls tools, reads the results and decides what to do next. The Model Context Protocol (MCP), published by Anthropic in November 2024, is an open standard for connecting models to tools and data sources.

---

## 10. Key technologies around language models

**10.1 Embeddings and vector search.** An embedding model turns a text into a vector, a list of numbers that represents its meaning. Vector search compares the vector of a question with the vectors of stored passages and returns the closest ones. It finds passages that share meaning even when they share no words, but it can miss exact names, codes and figures.

**10.2 Retrieval-augmented generation.** Retrieval-augmented generation (RAG) first searches a collection of documents and then gives the passages found to the model so that it answers from them. The term comes from a 2020 paper by Patrick Lewis and colleagues. RAG allows answers with sources, uses private or recent documents, and avoids retraining the model.

**10.3 Chunking.** Before documents can be searched they are cut into smaller pieces called chunks. Chunks that are too large mix several subjects and blur the search. Chunks that are too small lose the context needed to understand them. Cutting at natural boundaries, such as sections or clauses, usually works better than cutting at a fixed length.

**10.4 Fine-tuning.** Fine-tuning continues the training of an existing model with specialized examples. It is useful for teaching a style, a format or a narrow task. It is a poor way to add facts that change often, for which RAG is a better choice.

**10.5 Quantization.** Quantization stores the weights of a model with fewer bits, for example 4 instead of 16. The model needs much less memory and runs on modest hardware, usually with a small loss of quality.

**10.6 Diffusion models.** Diffusion models create images by starting from random noise and removing it step by step until a picture that matches the description appears. Stable Diffusion, released in 2022, made this technology widely available.

---

## 11. Principal uses of AI

**11.1 Health.** AI helps to read medical images, prioritize urgent cases and search for new drugs. In 2020 AlphaFold 2 predicted the shape of proteins with accuracy close to laboratory methods, a problem open for about fifty years. The 2024 Nobel Prize in Chemistry recognized this line of work.

**11.2 Finance.** Banks and insurers use machine learning to detect fraud, estimate credit risk and monitor transactions for money laundering. These uses affect people directly, so errors and bias have serious consequences.

**11.3 Industry and logistics.** Companies use AI to forecast demand, plan delivery routes, inspect products with cameras and predict when a machine will fail so that it can be repaired in time.

**11.4 Language and office work.** Language models translate, summarize, draft messages, answer customer questions and search internal documents. They save the most time when a person reviews the result.

**11.5 Software development.** Coding assistants suggest, explain, test and review code. They speed up routine work but can introduce subtle errors or insecure code.

**11.6 Education, science and creativity.** AI is used for personalized tutoring, weather forecasting, the analysis of scientific data, and the creation of images, music and video. These uses raise questions about authorship, copyright and academic honesty.

**11.7 Transport and robotics.** Driver assistance, autonomous vehicles, warehouse robots and drones combine computer vision with planning. The hardest part is handling rare situations safely.

---

## 12. Limits and risks

**12.1 Hallucinations.** A hallucination is a statement produced by a model that sounds convincing but is false or invented, such as a citation that does not exist. It happens because the model generates likely text and does not check whether it is true. Providing sources, requiring citations and allowing the system to say that it does not know all reduce the problem, but do not remove it.

**12.2 Bias.** Models learn the prejudices present in their data. A well-known case is a recruiting tool that Amazon abandoned, reported in 2018, because it penalized résumés that mentioned women's activities. Bias can enter through the data, the labels, the objective or the way the system is used.

**12.3 Lack of explanation.** A deep network may have billions of parameters, and it is hard to say why it gave a particular answer. This is called the black box problem. It matters most when the decision affects a person who has the right to an explanation.

**12.4 Privacy.** Models can memorize personal data from their training, and users can reveal confidential information in their prompts. Common protections are collecting less data, removing identifiers, using local models and signing data processing agreements.

**12.5 Prompt injection.** In a prompt injection attack, someone hides instructions in a message, web page or document so that the model obeys them instead of its owner. No complete solution is known. Defenses include treating external text as untrusted, limiting the permissions of agents and asking a person to approve sensitive actions.

**12.6 Misinformation, work and environment.** Generated text, voices and video make fraud and disinformation cheaper. Automation changes jobs and the skills they require. Training and running large models also consumes considerable electricity and water.

---

## 13. AI governance

**13.1 What AI governance means.** AI governance is the set of rules, roles, processes and technical controls that keep AI systems lawful, safe, fair and accountable during their whole life, from design to retirement. It answers practical questions: who approves a system, who is responsible when it fails, what evidence is kept, and how it can be stopped.

**13.2 Common principles.** Most frameworks agree on similar principles: human oversight, fairness, transparency, privacy, safety and security, and accountability. The difficult part is turning them into controls that can be checked.

**13.3 First international agreements.** In May 2019 the OECD adopted its AI Principles, the first intergovernmental standard on AI. In November 2021 the member states of UNESCO adopted a Recommendation on the Ethics of Artificial Intelligence.

**13.4 Standards and frameworks.** NIST, the United States standards institute, published the AI Risk Management Framework in January 2023. It is voluntary and organized around four functions: govern, map, measure and manage. In December 2023 the standard ISO/IEC 42001 defined the requirements for an AI management system that an organization can certify.

**13.5 The European approach.** The European Union's AI Act entered into force on 1 August 2024 and applies in stages. It classifies systems by risk: some practices are banned, high-risk systems carry strict duties, certain systems must inform users that they are dealing with AI, and the rest have few obligations. For the exact duties and dates, always consult the regulation and its amendments.

**13.6 Different national paths.** Countries have chosen different routes. The European Union adopted one general law. The United States has relied on existing laws, agencies and state rules. The United Kingdom has favored guidance from sector regulators, and it hosted the first global AI Safety Summit at Bletchley Park in November 2023. China has issued specific rules for recommendation algorithms, synthetic content and generative AI services.

**13.7 Controls inside an organization.** Good governance is visible in daily practice: an inventory of AI systems, a risk assessment before launch, an approved list of tools, tests for quality and bias, human review of important decisions, logs that allow an audit, a plan for incidents, and training for employees.

**13.8 Model cards and documentation.** A model card is a short document that states what a model is for, how it was evaluated, and where it should not be used. The idea was proposed by Margaret Mitchell, Timnit Gebru and colleagues in a paper presented in 2019.

**13.9 Governance of RAG systems.** A governed RAG system adds controls to the basic design. It answers only from approved documents, cites its sources, excludes outdated versions, refuses when it finds no evidence, checks inputs and outputs, and records each decision so that it can be audited later.

---

## 14. Lessons from the history of AI

**14.1 Cycles of promise and disappointment.** AI has moved in waves. The perceptron and expert systems were both presented as the solution to intelligence, and both were followed by a winter. Claims about any new technique should be checked with measurements.

**14.2 Old ideas, new scale.** Neural networks were proposed in 1943, learned to use hidden layers in 1986 and became dominant only after 2012. Data and computing power often mattered as much as the original idea.

**14.3 Governance arrives after the technology.** The first widely adopted AI principles date from 2019 and the first comprehensive law from 2024, decades after the first systems. Organizations that adopt AI should not wait for the law to set their own controls.
