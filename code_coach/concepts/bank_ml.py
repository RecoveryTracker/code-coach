"""Machine learning: the ideas and the vocabulary, for interviews and for reading about it.

Added 2026-12-16 with the Workbook's machine-learning pages (372-381), which build k-NN, a line fit, gradient
descent, a perceptron and k-means by hand in Python. These questions are the words and reasons around them.
"""
from code_coach.concepts import Topic, _q

TOPICS = (
    Topic(
        id="ml-basics",
        name="Machine Learning Basics",
        blurb="What a model is, what it learns from, and the main kinds of learning.",
        order=1000,
        group="Machine learning",
        questions=(
            _q(
                "What is machine learning, in one or two sentences?",
                "Writing a program whose behaviour comes from data instead of hand-written rules. "
                "You choose a family of functions with adjustable numbers in them (a model), show it "
                "examples, and an algorithm tunes those numbers until the model's outputs match the "
                "examples well. The hope is that it then does well on examples it has never seen.",
            ),
            _q(
                "What are features and labels?",
                "Features are the numbers that describe one example: a house's size, its number of "
                "rooms, its age. The label is the answer you want the model to predict for it, such "
                "as its price or whether an email is spam. A dataset is a table with one row per "
                "example, a column per feature, and usually one label column.",
            ),
            _q(
                "What is the difference between supervised and unsupervised learning?",
                "In supervised learning every training example comes with its label, and the model "
                "learns to predict labels: k-nearest neighbours, linear regression and the perceptron "
                "are supervised. In unsupervised learning there are no labels, and the job is to find "
                "structure on its own, such as groups of similar examples: k-means clustering is "
                "unsupervised.",
            ),
            _q(
                "What is the difference between classification and regression?",
                "Both are supervised. Classification predicts a category from a fixed set: spam or "
                "not, cat or dog. Regression predicts a number on a continuous scale: a price, a "
                "temperature. The difference decides the error you measure, such as accuracy or "
                "precision for classification and mean squared error for regression.",
            ),
            _q(
                "What are a model's parameters, and how are they different from hyperparameters?",
                "Parameters are the numbers training adjusts, like the weight and bias of y = w * x "
                "+ b or the weights of a neural network. Hyperparameters are choices you make before "
                "training that training does not change: k in k-nearest neighbours, the learning "
                "rate, the number of epochs. You pick hyperparameters by trying several and comparing "
                "them on held-out data.",
            ),
            _q(
                "Why do features often need to be scaled?",
                "Many methods add up or compare features directly, so a feature measured in "
                "thousands swamps one measured in single digits. Distances in k-NN and k-means would "
                "depend almost entirely on the big one, and gradient descent takes awkward zigzag "
                "steps. Min-max scaling to 0..1 or standardising to mean 0 and standard deviation 1 "
                "puts them on an equal footing.",
            ),
            _q(
                "How does k-nearest neighbours make a prediction?",
                "It keeps every training example. For a new point it measures the distance to all of "
                "them, takes the k closest, and returns the label most of them have (or, for "
                "regression, the average of their values). There is no training step, so it is "
                "quick to set up but slow to predict on large data, and it depends heavily on "
                "feature scaling and on the choice of k.",
            ),
            _q(
                "What is linear regression?",
                "Fitting a straight line, or with several features a flat plane, y = w1 * x1 + w2 * "
                "x2 + ... + b, so that the predictions are as close as possible to the true values, "
                "usually by making the mean squared error smallest. For one feature it has a "
                "closed-form answer called least squares. It is simple, fast and easy to explain, and "
                "a good first baseline for any regression problem.",
            ),
            _q(
                "What is a perceptron, and what can one not learn?",
                "One artificial neuron: it multiplies each input by a weight, adds a bias, and "
                "outputs 1 if the total is above zero. Its learning rule nudges the weights whenever "
                "it gets an example wrong. It can only separate classes with a straight line, so it "
                "can learn AND and OR but never XOR. Stacking neurons in layers, with a non-linear "
                "step between them, is what removes that limit.",
            ),
            _q(
                "What is a neural network, in plain words?",
                "Layers of simple units like the perceptron, where each layer's outputs are the next "
                "layer's inputs, with a non-linear function such as ReLU applied in between. With "
                "enough units it can approximate almost any function. It is trained by gradient "
                "descent, with backpropagation working out the gradient for every weight in one "
                "backward pass through the layers.",
            ),
            _q(
                "How does k-means clustering work?",
                "Pick k starting centroids. Assign every point to its nearest centroid, move each "
                "centroid to the mean of the points assigned to it, and repeat until nothing moves. "
                "You choose k yourself, the result depends on the starting centroids (so real code "
                "tries several starts and keeps the best), and it assumes roughly round clusters of "
                "similar size.",
            ),
            _q(
                "What is the difference between a model and an algorithm in machine learning?",
                "The algorithm is the procedure that learns, such as gradient descent or the k-means "
                "loop. The model is what it produces: the trained function with its learned numbers, "
                "which you save and use to make predictions. One algorithm can train many models, "
                "and the same kind of model can be trained by different algorithms.",
            ),
            _q(
                "What is a feature vector and why is everything turned into numbers?",
                "A feature vector is one example written as a list of numbers, one per feature. "
                "Models only do arithmetic, so everything must become numbers first: categories "
                "become one-hot columns of 0s and 1s, text becomes word counts or embeddings, images "
                "become pixel values. How you turn raw data into features often matters more than "
                "which model you pick.",
            ),
            _q(
                "What is an embedding?",
                "A learned list of numbers that stands for something like a word, a product or a "
                "user, placed so that similar things end up close together. Distance between "
                "embeddings then measures similarity, which is what powers search, recommendations "
                "and the input layers of language models. They are learned as a by-product of "
                "training a network on a related task.",
            ),
            _q(
                "What is a large language model, in machine learning terms?",
                "A very large neural network, usually a transformer, trained on huge amounts of text "
                "to predict the next token from the tokens before it. That single supervised task, "
                "with labels taken from the text itself, teaches it grammar, facts and patterns of "
                "reasoning. It generates text by predicting a token, adding it to the input, and "
                "repeating.",
            ),
        ),
    ),
    Topic(
        id="ml-evaluation",
        name="Training and Evaluating Models",
        blurb="Loss, gradient descent, overfitting, and how to tell whether a model is any good.",
        order=1010,
        group="Machine learning",
        questions=(
            _q(
                "Why do you split data into training and test sets?",
                "A model can memorise the examples it trained on, so its score on them says little "
                "about new data. Holding some examples back, training on the rest and scoring on the "
                "held-back ones estimates how it will do in real use. The test set must stay unseen "
                "until the end: tuning choices against it quietly leaks it into training.",
            ),
            _q(
                "What is a validation set, and how is it different from a test set?",
                "When you tune hyperparameters, you compare candidates on data the model did not "
                "train on: that is the validation set. Because you choose by it, it stops being an "
                "unbiased judge, so a separate test set is kept aside and used once, at the very "
                "end, to report the final score.",
            ),
            _q(
                "What is cross-validation?",
                "Splitting the data into k folds and training k times, each time holding out a "
                "different fold for scoring and training on the rest, then averaging the k scores. "
                "Every example is tested exactly once. It gives a steadier estimate than one split, "
                "which matters most when there is little data, at the cost of training k times.",
            ),
            _q(
                "What is overfitting, and how do you spot it?",
                "The model learns the noise and quirks of its training data instead of the general "
                "pattern, so it scores very well on training data and much worse on new data. The "
                "sign is a big gap between training and validation scores. Remedies include more "
                "data, a simpler model, regularisation, and stopping training early.",
            ),
            _q(
                "What is underfitting?",
                "The model is too simple to capture the pattern, such as a straight line through "
                "data that curves, so it does badly even on the data it trained on. Training and "
                "validation scores are both poor. The fix is a more flexible model, better features, "
                "or training for longer.",
            ),
            _q(
                "What is the bias-variance trade-off?",
                "Bias is error from a model too simple to fit the truth; variance is error from a "
                "model so flexible that it changes a lot with the particular training sample. Making "
                "a model more flexible lowers bias and raises variance. The best model sits between "
                "underfitting (high bias) and overfitting (high variance).",
            ),
            _q(
                "What is a loss function?",
                "A single number that measures how wrong the model's predictions are on some data, "
                "where lower is better: mean squared error for regression, cross-entropy for "
                "classification. Training is the search for parameters that make the loss small, "
                "so the loss you choose decides what 'good' means to the model.",
            ),
            _q(
                "Why does mean squared error square the errors?",
                "Squaring makes every error positive, so misses in both directions cannot cancel "
                "out, and it punishes big misses much more than small ones: an error of 4 costs 16, "
                "four times an error of 2. It also has a smooth gradient, which suits gradient "
                "descent. If big outliers should not dominate, mean absolute error is the gentler "
                "choice.",
            ),
            _q(
                "How does gradient descent work?",
                "Start with some parameters, work out the gradient of the loss (the direction in "
                "which it rises fastest), and take a small step the opposite way: w = w - lr * dw. "
                "Repeat until the loss stops falling. Each step looks at the errors on the data, so "
                "the parameters drift towards values that fit it. Almost all neural networks are "
                "trained this way.",
            ),
            _q(
                "What happens if the learning rate is too high or too low?",
                "Too low and training crawls, taking a huge number of steps and possibly stopping "
                "before it gets anywhere useful. Too high and each step overshoots the bottom of the "
                "valley, so the loss bounces around or grows without end. Common practice is to try "
                "a few values on a log scale, such as 0.1, 0.01 and 0.001, and watch the loss curve.",
            ),
            _q(
                "What is stochastic or mini-batch gradient descent, and why is it used?",
                "Instead of working out the gradient over the whole dataset for every step, it uses "
                "one example (stochastic) or a small batch of them (mini-batch). Each step is far "
                "cheaper and a little noisy, and the noise even helps escape poor spots. With "
                "millions of examples, full-batch steps would simply be too slow.",
            ),
            _q(
                "What are precision and recall, and when does each matter more?",
                "Precision is the share of positive predictions that were right; recall is the share "
                "of real positives that were found. A spam filter wants high precision, because "
                "losing a real email is worse than letting some spam through. A disease screen wants "
                "high recall, because missing a sick patient is worse than a false alarm. Raising "
                "one usually lowers the other.",
            ),
            _q(
                "Why can accuracy be misleading?",
                "On imbalanced data a useless model can score highly. If 99 in 100 transactions are "
                "honest, always answering 'honest' is 99% accurate and catches no fraud at all. "
                "Compare against that kind of baseline, and look at the confusion matrix, precision, "
                "recall and F1 to see which mistakes the model really makes.",
            ),
            _q(
                "What is regularisation?",
                "Adding a penalty to the loss for large weights, so the model prefers simpler "
                "explanations and overfits less. L2 regularisation adds the sum of squared weights "
                "and shrinks them all a little; L1 adds the sum of absolute weights and tends to push "
                "some to exactly zero, which also selects features. Dropout plays a similar role in "
                "neural networks.",
            ),
            _q(
                "What is data leakage?",
                "Information getting into training that would not be available when the model is "
                "really used, which makes it look far better in testing than it will be in practice. "
                "Examples: scaling with statistics computed on the whole dataset before splitting, "
                "or a feature that is only filled in after the outcome is known. Split first, and fit "
                "every preparation step on the training data only.",
            ),
        ),
    ),
)
