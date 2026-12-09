# QC 4 study guide: AI/ML fundamentals, TensorFlow and vector databases

Covers weeks 6 to 8. The QC round has two parts: a multiple-choice quiz and a spoken audit where you explain ideas out loud. The quiz mostly asks you to pick the right tool for a scenario. In the audit, a short explanation with one example and one reason scores well.

How to use this guide:

1. Read one part at a time. Each part ends with the day pages to reread if a section feels thin.
2. Cover the "Say it out loud" lines and try to produce them yourself before reading them.
3. Do the self-test at the end without looking back, then check the answer key.

A good spoken answer gives the definition in one sentence, then an example, then the reason it matters or the trade-off.

## Part 1: Machine learning fundamentals (week 6)

### 1.1 Types of learning

| Type | Data it learns from | What it produces | Example |
|---|---|---|---|
| Supervised | Inputs with known answers (labels) | A prediction for new inputs | Flagging spam, predicting rent |
| Unsupervised | Inputs only, no labels | Structure found in the data | Grouping shoppers by behaviour |
| Reinforcement | Rewards from actions in an environment | A policy for choosing actions | A game-playing agent |

To tell supervised from unsupervised, ask whether the historical records include the answer you want to predict. If they do, the problem is supervised.

Supervised learning splits again by the kind of answer:

- **Classification** predicts a category. Two categories is binary classification (approve or reject); more is multi-class (which of ten digits).
- **Regression** predicts a number on a continuous scale (a price, a temperature, a delivery time).

To classify a scenario, find the thing being predicted and ask whether it is a label or a quantity. "Will this subscriber cancel?" is classification even though the output may be a probability, because the answer is one of two categories. "How many days until this subscriber cancels?" is regression.

> **Say it out loud.** Supervised learning trains on labelled examples to predict the label for new data. Unsupervised learning has no labels and looks for structure such as groups. Within supervised learning, classification predicts a category and regression predicts a continuous number.

### 1.2 Linear regression and mean squared error

Linear regression fits a straight line, `y = mx + c`, through the data. `m` is the slope and `c` is the intercept. "Best fit" has a precise meaning: the line whose predictions have the smallest **mean squared error (MSE)**, the average of the squared differences between predicted and actual values.

Two ways to find that line:

- **Ordinary least squares (OLS)** solves for `m` and `c` directly with a formula.
- **Gradient descent** starts with a guess and repeatedly nudges `m` and `c` in the direction that lowers the error.

Squaring the errors, instead of adding them up raw, does three things:

1. Errors of +5 and -5 would cancel to zero if summed raw. Squaring makes every error positive.
2. Squaring punishes big misses much more than small ones (an error of 10 costs 100, an error of 2 costs 4).
3. The squared function is smooth, so it has a derivative everywhere, which gradient descent needs.

### 1.3 K-Means clustering

K-Means is the standard unsupervised algorithm for grouping similar rows. The steps:

1. Pick K, the number of clusters.
2. Place K centroids (starting points).
3. Assign every point to its nearest centroid.
4. Move each centroid to the mean of the points assigned to it.
5. Repeat 3 and 4 until assignments stop changing.

To choose K, the **elbow method** runs K-Means for several values of K and plots WCSS (within-cluster sum of squares, how tight the clusters are) against K. WCSS always falls as K grows, so you look for the bend where adding another cluster stops helping much. The **silhouette score** is the alternative: it measures how well each point sits in its own cluster compared with the next nearest one.

Scale the features before clustering. K-Means works on distance, so a feature measured in tens of thousands (income) will swamp one measured in tens (age) unless both are on the same scale.

> **Say it out loud.** K-Means assigns each point to the nearest of K centroids, moves each centroid to the mean of its points, and repeats until nothing changes. I choose K with the elbow method or the silhouette score, and I scale features first because the algorithm is distance-based.

### 1.4 The perceptron and why networks need activations

A **perceptron** is one artificial neuron: multiply each input by a weight, add a bias, pass the sum through an activation function. In symbols, `output = activation(w·x + b)`.

Its limit: it draws a single straight line (or flat plane) between classes, so it only solves **linearly separable** problems. AND, OR and NOT can each be split with one line. **XOR** cannot, because its two "true" cases sit on opposite corners, and that is the usual reason given for adding hidden layers.

A **multi-layer perceptron (MLP)** fixes this. Each hidden neuron draws its own line, and the next layer combines those lines into a bent boundary. This only works if the neurons use a non-linear activation. Without one, a stack of layers collapses mathematically into a single linear function, no matter how deep it is.

Which activation goes where:

| Activation | Where | Why |
|---|---|---|
| ReLU | Hidden layers (the default) | Cheap to compute, eases vanishing gradients |
| Tanh | Hidden layers, when zero-centred output helps | Outputs between -1 and 1 |
| Sigmoid | Output layer, binary classification | One value between 0 and 1, read as a probability |
| Softmax | Output layer, multi-class classification | One probability per class, summing to 1 |

Decision rule for the output layer: two classes, sigmoid; more than two classes, softmax; predicting a number, no activation (linear).

### 1.5 CNNs for images

A plain dense network flattens an image into a long list of pixels, which throws away the layout and needs a weight for every pixel-to-neuron pair. A **convolutional neural network (CNN)** is built for grids of pixels:

- A small **filter** slides across the whole image, so the same few weights are reused everywhere and the network has far fewer parameters.
- Neighbouring pixels stay neighbours, so the spatial structure of the image is kept.
- A filter that detects an edge finds it wherever it appears in the image.
- **Pooling** shrinks the feature maps and keeps the strongest signals.

Recurrent networks (RNNs) are the matching choice for sequences such as text or time series.

### 1.6 TensorFlow basics

A **tensor** is a multi-dimensional array, the data structure every TensorFlow computation runs on. Its **rank** is its number of dimensions:

| Rank | Name | Example |
|---|---|---|
| 0 | Scalar | `7` |
| 1 | Vector | `[1, 2, 3]` |
| 2 | Matrix | A table of rows and columns |
| 3+ | Higher-rank tensor | A batch of colour images |

Three kinds of value:

- **`tf.constant`**: fixed, never changes.
- **`tf.Variable`**: changes during training. Weights and biases are Variables, because training exists to update them.
- **Placeholder**: a TensorFlow 1 idea, an empty input slot filled in when the graph ran. TensorFlow 2 removed it; you pass data as ordinary function arguments.

In TensorFlow 1 you first described the whole computation as a **graph**, then ran it inside a **Session**. Nothing was computed until the session ran. TensorFlow 2 uses **eager execution**: each line runs immediately, like normal Python. When you want graph speed back, decorate a function with **`@tf.function`** and TensorFlow compiles it into an optimised graph.

**TensorBoard** is the visual dashboard for training: loss and accuracy curves over time, the model graph, histograms of weights, and side-by-side comparison of runs.

**Reread:** [W6D1 ML intro and supervised learning](../docs/weeks/week-06/day-1-ml-intro-and-supervised-learning.html), [W6D2 clustering and K-Means](../docs/weeks/week-06/day-2-clustering-and-k-means.html), [W6D3 deep learning concepts](../docs/weeks/week-06/day-3-deep-learning-concepts.html), [W6D4 TensorFlow introduction](../docs/weeks/week-06/day-4-tensorflow-introduction.html), [W6D5 perceptrons and TensorFlow basics](../docs/weeks/week-06/day-5-perceptrons-and-tensorflow-basics.html)

## Part 2: Training networks with TensorFlow and Keras (week 7)

### 2.1 Backpropagation and gradient descent

Training is a loop of four moves:

1. **Forward pass.** Feed inputs through the network to get predictions.
2. **Loss.** Measure how wrong the predictions are.
3. **Backward pass (backpropagation).** Work from the output layer back to the input, using the **chain rule of calculus** to compute how much each weight contributed to the loss. That number is the weight's gradient.
4. **Update.** Move each weight a small step against its gradient.

The update rule is `w = w − learning_rate × gradient`. Backpropagation computes the gradients and gradient descent uses them, so name them as two separate jobs when you explain a training step.

Types of gradient descent, by how much data each update uses:

| Type | Data per update | Trade-off |
|---|---|---|
| Batch | The whole dataset | Stable but slow and memory-hungry |
| Stochastic (SGD) | One sample | Fast but noisy |
| Mini-batch | A small batch (often 32) | The usual choice, balances both |

**Adam** is the most common optimiser. It adapts the step size per weight as training goes.

The **learning rate** is the size of each step, and the loss curve shows when it is wrong. A loss that bounces up and down and never settles means the learning rate is too high: the steps overshoot the minimum. Lower it, use Adam, or add batch normalisation. A loss that falls very slowly means the learning rate is too low.

### 2.2 Choosing a loss function

| Task | Loss |
|---|---|
| Predicting a number | Mean squared error (MSE) |
| Two classes | Binary cross-entropy |
| Many classes, labels one-hot encoded (`[0, 0, 1]`) | Categorical cross-entropy |
| Many classes, labels as integers (`2`) | Sparse categorical cross-entropy |

The loss and the output activation go together: sigmoid with binary cross-entropy, softmax with one of the categorical pair. The only difference between the two categorical losses is the format of the labels.

### 2.3 The Keras workflow

Always the same order:

1. **Define** the model (its layers).
2. **Compile** it: choose optimiser, loss and metrics.
3. **Fit**: train on the data.
4. **Evaluate** on data it has not seen.
5. **Predict** on new inputs.

```python
model = keras.Sequential([
    keras.layers.Dense(64, activation="relu"),
    keras.layers.Dense(10, activation="softmax"),
])
model.compile(optimizer="adam",
              loss="sparse_categorical_crossentropy",
              metrics=["accuracy"])
model.fit(x_train, y_train, epochs=10, validation_split=0.2)
model.evaluate(x_test, y_test)
```

You cannot fit before compiling, because the model has no loss or optimiser yet.

### 2.4 Sequential versus Functional API

- **Sequential**: a straight stack of layers. One input, one output, each layer feeds the next.
- **Functional**: layers are wired like function calls, so the model can have several inputs, several outputs, shared layers, branches and skip connections.

The moment a model needs two different kinds of input (say a photo and a row of numbers), it needs the Functional API: build one branch per input, then join them with a `Concatenate` layer and continue to the output.

### 2.5 Overfitting and its fixes

**Overfitting** shows up as a gap: training accuracy very high, validation accuracy much lower. The model memorised its training data and does not generalise. **Underfitting** is the opposite: both scores are poor because the model is too simple or under-trained.

Fixes for overfitting:

- **Dropout** randomly switches off a fraction of neurons on each training step. The network cannot lean on any single neuron, so what it learns holds up better on new data. Dropout is off at prediction time.
- **Early stopping** watches validation loss and, when it stops improving, stops training and restores the best weights. In Keras this is the `EarlyStopping` callback.
- L1 or L2 regularisation penalises large weights (details in Part 3).
- More data, or data augmentation.
- A simpler model.

**Batch normalisation** is mainly a training aid. It normalises the inputs of a layer across each mini-batch (mean 0, variance 1). Training becomes more stable and faster, higher learning rates become usable, and there is a mild regularising side effect.

The three callbacks are easy to mix up:

| Callback | Job |
|---|---|
| `EarlyStopping` | Stops training when the monitored metric stops improving |
| `ModelCheckpoint` | Saves the model (typically the best one so far) during training |
| `TensorBoard` | Writes logs for the TensorBoard dashboard |

To compare experiments, log each run to its own folder with the TensorBoard callback and view them side by side. Save a finished model with `model.save("model.keras")` and bring it back with `keras.models.load_model(...)`.

### 2.6 Autoencoders and anomaly detection

An **autoencoder** is a network trained to reproduce its own input. An **encoder** squeezes the input into a small **bottleneck**, and a **decoder** rebuilds the input from it. The bottleneck forces the network to learn the essential patterns.

For anomaly detection, train it **only on normal examples**. It becomes good at rebuilding normal data and bad at rebuilding anything else. At run time, measure the **reconstruction error** for each input and flag anything above a threshold. Because it needs no labels for the unusual cases, it suits problems where anomalies are rare and few or none of them are labelled.

### 2.7 TF-IDF

TF-IDF turns text into numbers for a classifier. Each word's score is:

**term frequency** (how often the word appears in this document) × **inverse document frequency** (how rare the word is across all documents).

A word scores high when it is frequent in one document and rare elsewhere. Words that appear everywhere ("the", "is") score near zero. Raw counts, by comparison, are dominated by those common words, which say nothing about the topic. The resulting vectors feed into Dense layers.

### 2.8 Restricted Boltzmann machines and collaborative filtering

**Collaborative filtering** recommends items from the pattern of everyone's ratings. A **restricted Boltzmann machine (RBM)** does this with two layers: visible units (the ratings a user gave) and hidden units (learned features, such as a taste for a genre). Feed in a user's known ratings, the hidden units activate, and the network reconstructs a full set of ratings, including predictions for items the user has not rated yet. The highest predicted ones are the recommendations.

**Reread:** [W7D1 MLP, backprop and digit classifier](../docs/weeks/week-07/day-1-mlp-backprop-and-digit-classifier.html), [W7D2 autoencoders, RBM and Sequential API](../docs/weeks/week-07/day-2-autoencoders-rbm-and-sequential-api.html), [W7D3 Functional API, layers and custom training](../docs/weeks/week-07/day-3-functional-api-layers-and-custom-training.html), [W7D4 custom training, TensorBoard and project workflow](../docs/weeks/week-07/day-4-custom-training-tensorboard-and-project-workflow.html), [W7D5 improving a model](../docs/weeks/week-07/day-5-improving-a-model-and-stretch-builds.html)

## Part 3: Feature engineering and model evaluation (week 8, day 1)

### 3.1 Encoding categories

Models need numbers, so text categories must be encoded.

- **Label (ordinal) encoding** maps each category to an integer. Use it when the categories have a real order: small < medium < large.
- **One-hot encoding** makes one 0/1 column per category. Use it when there is no order: country, colour, department.

If you label-encode an unordered column, the model reads the integers as a ranking and treats category 3 as "more" than category 1. When in doubt, ask whether sorting the categories means anything.

### 3.2 Missing values and outliers

For missing values:

- If only a few rows are affected, drop them.
- Otherwise impute: the mean or median for numbers, the mode (most frequent value) for categories.
- If the column has outliers or is skewed, use the median. One extreme value drags the mean but barely moves the median.

For outliers:

- Detect them with the **IQR rule** (values far outside the middle 50% of the data) or **Z-scores** (values many standard deviations from the mean).
- Handle them by removing them, capping them at a limit, or applying a log transform to pull in the long tail.

### 3.3 Regularisation and cross-validation

Regularisation adds a penalty for large weights to the loss, which discourages overfitting.

| | Penalty on | Effect |
|---|---|---|
| **L1 (Lasso)** | Absolute size of weights | Drives some weights to **exactly zero**, so it removes useless features (built-in feature selection) |
| **L2 (Ridge)** | Squared size of weights | Shrinks all weights toward zero but rarely to zero |

With many features, most of them probably noise, use L1.

**K-fold cross-validation** splits the data into K parts, trains on K−1 and tests on the remaining one, and rotates until every part has been the test set. Averaging the K scores gives a more trustworthy estimate than a single train/test split.

### 3.4 Precision, recall and F1

Everything starts from four counts:

| | Predicted positive | Predicted negative |
|---|---|---|
| **Actually positive** | True positive (TP) | False negative (FN) |
| **Actually negative** | False positive (FP) | True negative (TN) |

- **Precision** = TP / (TP + FP). Of everything flagged positive, how much was right?
- **Recall** = TP / (TP + FN). Of everything actually positive, how much was caught?
- **F1** = 2 × precision × recall / (precision + recall). The harmonic mean, which stays low unless both are good.

Worked example: a defect detector on 1,000 parts gives TP = 40, FP = 10, FN = 40, TN = 910.

- Precision = 40 / (40 + 10) = 0.80
- Recall = 40 / (40 + 40) = 0.50
- F1 = 2 × 0.80 × 0.50 / (0.80 + 0.50) = 0.80 / 1.30 ≈ 0.62
- Accuracy = (40 + 910) / 1000 = 0.95

Expect to do this arithmetic by hand. TN is not used in precision, recall or F1. The accuracy is 95% even though the detector misses half the defects.

Accuracy misleads on imbalanced data for that reason. When one class is rare, a model that always predicts the common class scores very high accuracy and is useless. In the example, predicting "no defect" for every part scores 92%. On imbalanced data report precision, recall, F1 or AUC.

Which of precision and recall to prioritise depends on which mistake costs more:

- If a missed positive is the expensive error (a disease goes undiagnosed, a fraud goes through), prioritise **recall**.
- If a false alarm is the expensive error (a real email lands in spam, an innocent customer is blocked), prioritise **precision**.

> **Say it out loud.** Precision is how many of my positive predictions were right; recall is how many of the real positives I found. F1 is their harmonic mean. I would not trust accuracy on imbalanced data, and I choose between precision and recall by asking which error is more costly.

**Reread:** [W8D1 feature engineering and model evaluation](../docs/weeks/week-08/day-1-feature-engineering-and-model-evaluation.html)

## Part 4: Vector databases and semantic search (week 8, days 2 to 4)

### 4.1 What a vector database is

An **embedding** is a list of numbers (a vector) produced by a model to represent the meaning of a piece of text, an image or audio. Things with similar meaning get vectors that sit close together.

A **vector database** stores embeddings and answers one question quickly: which stored vectors are most similar to this one? A SQL database is built for exact matches and ranges (`WHERE city = 'Toronto'`); it has no efficient way to find "the 5 rows closest in meaning". Vector databases use **approximate nearest neighbour (ANN)** indexes such as **HNSW** to search millions of vectors in milliseconds, trading a little accuracy for a lot of speed.

Use cases: semantic search, retrieval for RAG chatbots, recommendations, image and audio similarity, duplicate detection.

### 4.2 Chroma versus Pinecone

| | Chroma | Pinecone |
|---|---|---|
| Licence | Open source | Proprietary managed service |
| Where it runs | On your machine, embedded in your program | In the cloud |
| Best for | Prototyping and local development | Production at scale |

### 4.3 Core operations and concepts

- **Upsert** = update + insert. If the ID already exists, its record is overwritten; if not, a new record is created. Running the same upsert twice does not create duplicates.
- **Dimension**: an index is created for one vector length and rejects anything else. Every embedding model has a fixed output size: `all-MiniLM-L6-v2` produces 384 numbers, OpenAI's `text-embedding-3-small` produces 1,536. Change the embedding model and the old index no longer fits; writes fail with a dimension mismatch until you create a new index with the new dimension and re-embed the data.
- **Metadata** is extra fields stored beside each vector (source, date, author) that queries can filter on.
- A **namespace** is a partition inside one index. A query in one namespace never sees another's vectors.

The distance metrics are cosine similarity, Euclidean distance and dot product. Cosine is the default for text because it compares the direction of two vectors and ignores their length, and direction is what carries meaning. A long document and a short one about the same topic point the same way.

### 4.4 Multi-tenant design

When many customers share one application and each must only see its own data, there are two standard designs:

1. One namespace per customer. Each query targets exactly one namespace, so customers are fully isolated.
2. A customer ID in every vector's metadata, with a metadata filter applied on every query.

Either is an acceptable answer. Name both and say namespaces give the cleaner separation.

### 4.5 The semantic search pipeline

Indexing (done once, then as data changes):

1. Prepare and clean the text.
2. **Chunk** long documents into passages.
3. **Embed** each chunk.
4. Attach metadata.
5. **Upsert in batches.**

Querying (every search):

6. Embed the query **with the same model**.
7. Run a similarity search, with metadata filters if needed.
8. Return the top-k matches.

Be ready to explain two of these steps. Documents and queries must use the same embedding model because each model has its own vector space and its own dimension, so vectors from different models are not comparable, even when the dimensions happen to match. Embedding and upserting in batches means fewer API calls, stays inside rate limits and runs much faster than one item at a time.

### 4.6 Named entity recognition

**Named entity recognition (NER)** pulls named things out of text: people, organisations, places, dates. In a search pipeline, run NER on each chunk and store the entities as metadata. Queries can then combine meaning with exact filters, for example "passages about supply delays" restricted to chunks that mention a particular company.

**Reread:** [W8D2 vector databases, Chroma and Pinecone](../docs/weeks/week-08/day-2-vector-databases-chroma-and-pinecone.html), [W8D3 vector index management](../docs/weeks/week-08/day-3-vector-index-management.html), [W8D4 semantic search and embeddings](../docs/weeks/week-08/day-4-semantic-search-and-embeddings.html)

## Quick decision tables

**Scenario to technique**

| If the scenario says... | Think... |
|---|---|
| Past records include the outcome | Supervised |
| Predict a category | Classification |
| Predict an amount | Regression |
| Group things, no labels | Clustering (K-Means) |
| How many clusters? | Elbow method, silhouette score |
| Images | CNN |
| Two different input types into one model | Keras Functional API |
| Rare anomalies, few labels | Autoencoder, reconstruction error |
| Training great, validation poor | Overfitting: dropout, early stopping, regularisation |
| Loss jumping around | Learning rate too high |
| Many useless features | L1 (Lasso) |
| Missing numbers plus outliers | Median |
| Unordered categories | One-hot encoding |
| Rare positive class | Do not trust accuracy |
| Missing a positive is costly | Recall |
| Text similarity | Cosine |
| Local prototype vector store | Chroma |
| Writes fail after changing embedding model | Dimension mismatch |
| Many tenants in one index | Namespaces or metadata filter |

**Output layer and loss**

| Problem | Output activation | Loss |
|---|---|---|
| Regression | None (linear) | MSE |
| Binary classification | Sigmoid | Binary cross-entropy |
| Multi-class, one-hot labels | Softmax | Categorical cross-entropy |
| Multi-class, integer labels | Softmax | Sparse categorical cross-entropy |

## Self-test

Answer without looking back. The key follows.

### Multiple choice

1. A streaming service has years of records showing which subscribers cancelled. It wants to predict who will cancel next month. This is:
   A. Unsupervised clustering  B. Supervised classification  C. Supervised regression  D. Reinforcement learning

2. Which task is regression?
   A. Sorting support tickets by department  B. Deciding whether an X-ray shows a fracture  C. Estimating tomorrow's electricity demand in megawatts  D. Grouping news articles by topic

3. A library wants to discover natural groups of borrowers from their borrowing history, with no categories defined in advance. Which fits?
   A. Logistic regression  B. Linear regression  C. K-Means  D. A CNN

4. On an elbow plot, what is on the vertical axis?
   A. Learning rate  B. Validation accuracy  C. Within-cluster sum of squares  D. Number of features

5. A model must label a photo as one of five flower species. The output layer should use:
   A. Softmax  B. ReLU  C. Sigmoid  D. Tanh

6. Removing every activation function from a ten-layer network leaves a model that behaves like:
   A. A CNN  B. A single linear function  C. An autoencoder  D. K-Means

7. Which TensorFlow object would hold a layer's bias so training can change it?
   A. `tf.constant`  B. A placeholder  C. `tf.Variable`  D. A Session

8. Which statement about TensorFlow 2 is true?
   A. Every computation must run inside a Session  B. Code runs eagerly by default  C. Placeholders are required for inputs  D. Graphs can no longer be built

9. Labels are stored as integers 0 to 4. Which loss fits?
   A. Binary cross-entropy  B. MSE  C. Categorical cross-entropy  D. Sparse categorical cross-entropy

10. A model needs to output both a product category and a predicted price from the same input. Which Keras API?
    A. Sequential  B. Functional  C. Either works equally  D. Neither

11. Which callback saves the best version of a model while it trains?
    A. `EarlyStopping`  B. `TensorBoard`  C. `ModelCheckpoint`  D. `CSVLogger`

12. A factory has thousands of sensor readings from healthy machines and almost none from failing ones. Best approach to spot failures?
    A. Train a classifier on the failing examples only  B. Train an autoencoder on healthy readings and flag high reconstruction error  C. Linear regression on temperature  D. One-hot encode the readings

13. In a set of cooking recipes, which word is likely to get the highest TF-IDF score in one recipe?
    A. "the"  B. "add"  C. "saffron"  D. "and"

14. A column holds shirt sizes S, M, L, XL. Which encoding keeps the useful information with the fewest columns?
    A. One-hot  B. Label (ordinal)  C. TF-IDF  D. Min-max scaling

15. House prices in a dataset include a handful of mansions. Some prices are missing. Fill them with:
    A. The mean  B. The maximum  C. Zero  D. The median

16. A spam filter gives TP = 30, FP = 10, FN = 30, TN = 930. What is the F1-score?
    A. 0.50  B. 0.60  C. 0.75  D. 0.96

17. An email filter must almost never send a real message to the spam folder. Prioritise:
    A. Recall  B. Precision  C. Accuracy  D. F1 only

18. Which regularisation can leave a model using only 30 of its 500 input features?
    A. L2  B. Dropout  C. L1  D. Batch normalisation

19. You upsert a record with an ID that is already in the index. What happens?
    A. An error is raised  B. A duplicate is stored  C. The existing record is replaced  D. The index is rebuilt

20. An index was built for 384-dimension vectors. A teammate starts sending 1,536-dimension embeddings. The result:
    A. The vectors are truncated automatically  B. Writes are rejected for a dimension mismatch  C. Search gets slower but works  D. The metric switches to dot product

### Explain out loud

Aim for 30 to 60 seconds each: definition, example, reason.

1. Tell supervised and unsupervised learning apart, with one example of each.
2. What does "best fit" mean for a regression line, and why are the errors squared?
3. Walk through K-Means. Why does feature scaling matter for it?
4. Why can a single perceptron not learn XOR, and what changes when hidden layers are added?
5. Why is a CNN a better fit for images than a dense network?
6. Describe graphs and sessions in TensorFlow 1 and what replaced them in TensorFlow 2.
7. Explain one full training step, naming what backpropagation does and what gradient descent does.
8. Compare batch, stochastic and mini-batch gradient descent.
9. Your loss curve zigzags and never settles. What do you check and change?
10. When would you choose the Functional API over Sequential?
11. A model scores 98% on training data and 70% on validation data. Diagnose it and give three fixes.
12. What is batch normalisation for?
13. How does an autoencoder detect anomalies without labelled anomalies?
14. How does an RBM produce recommendations?
15. Why is TF-IDF better than counting words?
16. Label encoding versus one-hot encoding: when is each right, and what goes wrong if you pick the wrong one?
17. Define precision, recall and F1. Why can accuracy mislead?
18. Why would a team add a vector database when it already has a SQL database?
19. Compare Chroma and Pinecone.
20. Why cosine similarity for text?
21. Fifty client firms share one search application. How do you keep each firm's documents private?
22. List the steps of a semantic search pipeline, from raw documents to results.
23. Why must queries and documents use the same embedding model?
24. What is NER and how does it help search?

### Answer key (multiple choice)

| # | Answer | Why |
|---|---|---|
| 1 | B | Past outcomes are labels; cancel or stay is a category |
| 2 | C | The output is a continuous quantity |
| 3 | C | No labels, so clustering |
| 4 | C | WCSS against K |
| 5 | A | More than two classes needs softmax |
| 6 | B | Stacked linear layers collapse into one linear function |
| 7 | C | Trainable values are Variables |
| 8 | B | Eager by default; `@tf.function` builds graphs on request |
| 9 | D | Integer labels use the sparse version |
| 10 | B | Multiple outputs need the Functional API |
| 11 | C | `EarlyStopping` stops, `ModelCheckpoint` saves |
| 12 | B | Train on normal data, flag what it cannot rebuild |
| 13 | C | Frequent in one document, rare across the rest |
| 14 | B | Sizes have a real order |
| 15 | D | The median resists outliers |
| 16 | B | Precision 30/40 = 0.75, recall 30/60 = 0.50, F1 = 2 × 0.75 × 0.50 / 1.25 = 0.60 |
| 17 | B | The costly error is a false positive |
| 18 | C | L1 drives weights to exactly zero |
| 19 | C | Upsert updates when the ID exists |
| 20 | B | An index accepts one dimension only |

For the spoken questions, check yourself against the matching section: questions 1 to 6 are Part 1, 7 to 15 are Part 2, 16 and 17 are Part 3, 18 to 24 are Part 4.
