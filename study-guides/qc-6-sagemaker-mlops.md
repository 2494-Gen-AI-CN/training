# QC 6 study guide: AWS SageMaker and MLOps

Covers week 11, day 2, the last new topic of the program. The QC round has two parts: a multiple-choice quiz and a spoken audit where you explain ideas out loud. The quiz mostly asks you to pick the right SageMaker feature for a scenario. In the audit, a short explanation with one example and one reason scores well.

How to use this guide:

1. Read one part at a time, and follow the digit classifier through all of them. It is the same model from week 7.
2. Cover the "Say it out loud" lines and try to produce them yourself before reading them.
3. Learn the scenario table near the end. Most quiz questions are one of its rows.
4. Do the self-test without looking back, then check the answer key.

SageMaker is a trainer demo in this course, so you do not run it yourself. That is fine for this round: you need to know what each piece does, when to use it and why. You do not need to write SDK code from memory.

**A note on names.** AWS renamed Amazon SageMaker to **Amazon SageMaker AI** in December 2024. Questions mostly still say "SageMaker", and both mean the same service here. Some class names changed too. Part 7 lists the old and new ones.

**The whole topic in one paragraph.** Data sits in S3. A training job runs your script and writes `model.tar.gz` back to S3. The model is registered as a numbered version, and someone approves it. An endpoint serves it. CloudWatch watches it. A pipeline automates the steps, and MLOps is the practice of running all of this reliably.

## Part 1: What SageMaker is

### 1.1 A managed ML service

**Amazon SageMaker** is a fully managed AWS service for building, training, deploying and monitoring machine learning models. "Managed" means AWS runs the machines. You supply a script, the location of your data and a container image. SageMaker starts the machine, runs the job, stores the result and stops the machine.

Without it, a team would rent a server, install Python and TensorFlow, copy the data over, run the script, save the model and write a web server to answer requests.

### 1.2 SageMaker or Bedrock

| | Amazon Bedrock | Amazon SageMaker |
|---|---|---|
| Whose model | A foundation model a provider trained | Your own model |
| What you send | A prompt | Your model's input, such as 784 pixel values |
| How you pay | Usually per token | For the machine time of training and serving |
| Course example | The RAG chatbot and Project 2 | The week 7 digit classifier |

Google Cloud's equivalent of SageMaker is **Vertex AI**.

### 1.3 The lifecycle

| Stage | What happens | SageMaker piece |
|---|---|---|
| Prepare data | Collect, clean, label, split, store | S3 bucket |
| Build | Explore and write code | Notebooks in SageMaker Studio |
| Train and tune | Run the training script on a managed machine | Training job |
| Deploy | Serve predictions | Endpoint or batch transform |
| Monitor | Watch errors, latency and drift, then retrain if needed | CloudWatch metrics and alarms |

The stages form a loop. What you see while monitoring tells you when to train again.

> **Say it out loud.** SageMaker is a fully managed AWS service to build, train, deploy and monitor my own ML models. I bring the script and the data, and AWS runs the infrastructure. Bedrock is different: it gives me API access to foundation models someone else trained.

## Part 2: Studio, the execution role and the project layout

### 2.1 Studio and the domain

**SageMaker Studio** is a web-based workspace (an IDE) for machine learning. Notebooks, training jobs, experiments, pipelines, the model registry and endpoints are all reachable from it.

Studio lives inside a **domain**, the container for its users, storage and security settings. To set it up, you create a domain and add a **user profile** for each person.

### 2.2 The execution role

SageMaker does work on your behalf, so it needs permissions of its own. The **execution role** is the IAM role SageMaker assumes to:

- read training data from S3
- pull the container image from ECR, AWS's container image registry
- write the trained model back to S3
- write logs and metrics to CloudWatch

Two parts make it work. The **trust policy** says who may take the role on, and it must name `sagemaker.amazonaws.com`. The **permission policies** say what the role may do, for example `AmazonSageMakerFullAccess` plus read and write access to your bucket.

| | IAM user | Execution role |
|---|---|---|
| Who uses it | A person | The SageMaker service |
| Credentials | Long-term access keys | Temporary, issued each time |

**The classic failure.** A training job stops with `AccessDenied` on S3, although you can open the same bucket yourself. The job runs as the role, not as you. Fix the role: give it an S3 policy that covers that bucket and prefix. (The managed policy on its own only reaches buckets with certain words, such as `sagemaker`, in the name.)

> **Say it out loud.** The execution role is an IAM role SageMaker assumes to read data from S3, pull containers, write the model back and log to CloudWatch. Its trust policy names the SageMaker service. If a job gets AccessDenied on S3, I check the role's policies first, because the job runs as the role and not as my user.

### 2.3 Structuring the project and the data

Keep the code that runs in the cloud apart from the code that starts the job:

```text
digits/
  src/
    train.py            runs inside the training container
    requirements.txt    extra packages for the container
  launch.py             runs on your laptop and starts the job
```

Split the dataset once and store each part under its own S3 prefix, such as `train/`, `validation/` and `test/`. Every run then uses the same files, so runs can be compared fairly.

Inside the container the paths are fixed:

| Path | What it is | Environment variable |
|---|---|---|
| `/opt/ml/input/data/<channel>` | Where SageMaker puts each input channel, such as `train` | `SM_CHANNEL_TRAIN` for the `train` channel |
| `/opt/ml/model` | Where your script must save the model | `SM_MODEL_DIR` |

Anything saved outside the model folder does not become part of the model artifact.

> **Say it out loud.** I keep the data in S3 under separate train, validation and test prefixes, and the training code in its own script with a requirements file. SageMaker copies each channel into `/opt/ml/input/data`, and my script saves the model to `/opt/ml/model`, which it reads from `SM_MODEL_DIR`.

**Reread:** [W11D2 SageMaker and MLOps overview](../docs/weeks/week-11/day-2-sagemaker-and-mlops-overview.html), "Managed ML services", "Studio, the domain and the execution role" and "The lifecycle"

## Part 3: Training

### 3.1 Training job or notebook

| | Notebook | Training job |
|---|---|---|
| Good for | Exploring data, trying ideas, debugging | Full-size training that must be repeatable |
| Machine | Stays on until you stop it | Starts for the job and stops when it ends |
| Record | Depends on you; cells can run out of order | Script, settings, inputs and output are recorded |
| Automation | Awkward | A pipeline can start it |

Explore in a notebook. Once the code works and has to run at scale or run again, move it to a training job.

### 3.2 What happens during a training job

1. SageMaker starts the instance you chose.
2. It pulls the container image and copies the data from S3.
3. It runs your script.
4. It packs `/opt/ml/model` into `model.tar.gz` and uploads that to S3.
5. It stops the instance, and the billing stops too.

A **stopping condition** sets a maximum run time, which caps the cost of a job that goes wrong.

### 3.3 SavedModel and `model.tar.gz`

SageMaker's TensorFlow serving container runs **TensorFlow Serving**, and TensorFlow Serving loads the **SavedModel** format: the model's graph and weights, with named inputs and outputs. A `.keras` file is meant for loading back into Keras, so it does not work there.

In Keras 3 you write a SavedModel with `model.export("model/1")`. The `1` is a version folder that the serving container expects.

SageMaker expects all the model's files in one compressed archive in S3, `model.tar.gz`:

```text
model.tar.gz
  1/
    saved_model.pb
    variables/
```

That one file is the handover from training to deployment.

> **Say it out loud.** SageMaker's TensorFlow container uses TensorFlow Serving, which loads SavedModel. SageMaker expects the artifacts in one `model.tar.gz` in S3, so the training job packs the SavedModel into that archive, and the endpoint is created from it.

**Reread:** [W11D2](../docs/weeks/week-11/day-2-sagemaker-and-mlops-overview.html), "Training: the SavedModel artifact and a training job"

## Part 4: Deployment and inference

### 4.1 What an endpoint is

An **endpoint** is an HTTPS address that takes input and returns predictions. Three resources make one, in this order:

1. **Model**: the serving container image plus the S3 path of `model.tar.gz`.
2. **Endpoint configuration**: which model to run, and on what compute.
3. **Endpoint**: the running service built from that configuration.

### 4.2 Choosing the inference option

This is the most useful table in the guide. Ask two questions: is a caller waiting for the answer, and how steady is the traffic?

| Option | How it runs | You pay | Choose it for | Watch out for |
|---|---|---|---|---|
| **Real-time endpoint** | Instances that are always on | Per instance-hour, busy or idle | Steady traffic, low latency, GPU models | Cost while idle |
| **Serverless inference** | Scales with demand, down to zero | For the compute used while processing requests | Occasional or unpredictable traffic | Cold starts, no GPU |
| **Batch transform** | A job over a whole dataset, with no endpoint | For the time the job runs | Large datasets when nobody is waiting, such as overnight scoring | No live answers |

A **cold start** is the delay on a request that arrives when no capacity is warm, because the container and model must load first.

Worked example from the course: five requests a day cost a tiny fraction of a cent on serverless. An always-on `ml.m5.large` costs about US$2.76 a day for the same five requests.

> **Say it out loud.** A real-time endpoint runs on always-on instances, so latency is low and I pay by the hour. It fits steady traffic. Serverless scales to zero and I pay for what I use, so it fits occasional traffic if a cold start is acceptable. If I have millions of records and nobody waiting, I use batch transform and need no endpoint.

### 4.3 When an endpoint is slow or struggling

Start with the numbers. **Amazon CloudWatch** holds the endpoint's metrics, and they show which resource is short.

| What CloudWatch shows | Likely next step |
|---|---|
| High memory use, low CPU use | An instance type with more memory |
| High CPU use | A larger instance, or more instances with auto scaling |
| High `ModelLatency` | Time is spent in the model container: check CPU, memory and GPU, then the model itself |
| High `OverheadLatency` | Time is spent in SageMaker around the container, not in the model |
| Rising `Invocation5XXErrors` | The container or service is failing: read the logs, and roll back if a release caused it |

Adding CPU to an endpoint that is short of memory does not help. Neither does retraining, because accuracy and latency are separate problems.

**Auto scaling** adds and removes instances behind a real-time endpoint as traffic changes.

> **Say it out loud.** If latency jumps after a deployment, I look at the endpoint's CloudWatch metrics first: CPU, memory, model latency and errors. Then I change what is actually short. High memory with low CPU means an instance type with more memory.

**Reread:** [W11D2](../docs/weeks/week-11/day-2-sagemaker-and-mlops-overview.html), "Endpoints: real-time, serverless and testing predictions"

## Part 5: Experiments, the Model Registry and safe releases

### 5.1 Experiment tracking

**Experiment tracking** records the parameters, metrics and output files of every training run, so you can compare runs side by side, pick the best and reproduce it. In week 7 you kept that table by hand.

Example: you train the digit classifier with five learning rates. The tracker shows the validation accuracy of each, and you can see which settings produced the best one.

On SageMaker the current tool is **managed MLflow**. Older material says **SageMaker Experiments**. The idea is the same.

### 5.2 The Model Registry

The **SageMaker Model Registry** is a central catalogue of trained models. Versions of the same model sit in a **model package group**. Each version points at its artifact in S3 and its container image, and can carry its metrics. Each has an approval status:

- `PendingManualApproval`
- `Approved`
- `Rejected`

Why not just keep the model files in an S3 folder?

| The registry adds | Why it matters |
|---|---|
| Version history | You know exactly which version is live |
| An approval step | Nothing ships without a review, which regulated industries need |
| Lineage | You can trace which data and which job produced a version |
| Easy rollback | The earlier approved version is still there to redeploy |
| A trigger | A change of status can start an automated deployment |

**Keep these two apart.** Experiment tracking compares many *runs* to find a good model. The registry manages the *versions* you may release.

> **Say it out loud.** The Model Registry is a catalogue of model versions in a model package group. Each version has its artifact and an approval status: pending, approved or rejected. Compared with files in S3, I get version history, lineage, an approval gate and easy rollback, and approving a version can trigger its deployment.

### 5.3 Blue/green deployment and rollback

Replacing a live model directly is risky, because every user meets a bad version at once. In a **blue/green deployment** the new version (green) starts beside the old one (blue), traffic moves over, and the old one is removed only after the new one proves healthy.

| Traffic shifting | How traffic moves |
|---|---|
| All at once | Everything moves in one step, then is watched |
| **Canary** | A small share first, then the rest |
| Linear | In equal steps |

**Auto-rollback** depends on CloudWatch alarms that you set up before the deployment. If errors or latency cross the limit while traffic is shifting, SageMaker sends all traffic back to the old version.

These guardrails work on real-time endpoints and not on serverless ones.

A related feature is **production variants**: one real-time endpoint can host several model versions and split traffic between them by weight. That is how you would run an A/B test.

> **Say it out loud.** To release a new version safely I use a blue/green deployment with canary shifting. A small share of traffic goes to the new version while CloudWatch alarms watch errors and latency. If an alarm fires, SageMaker rolls back automatically, so only a few users ever saw the problem.

**Reread:** [W11D2](../docs/weeks/week-11/day-2-sagemaker-and-mlops-overview.html), "Experiments, the Model Registry and rollback"

## Part 6: MLOps, Pipelines and CI/CD

### 6.1 What MLOps is

**MLOps** applies DevOps practices to machine learning: versioning, automating, testing, deploying and monitoring models.

ML needs more than ordinary DevOps because a model depends on code *and* data. The code can stay exactly the same while the model gets worse, because the live data has moved away from the training data. That is **data drift**.

What MLOps gives a team:

- **Reproducible** models: the data, code and settings behind a version are known.
- **Faster releases** with fewer manual mistakes.
- **Controlled deployment**: checks and approval before anything ships.
- **Accuracy that lasts**: monitoring shows when to retrain.

> **Say it out loud.** MLOps is DevOps for machine learning: versioning, automating, testing, deploying and monitoring models. It matters because a model depends on data as well as code, so it can get worse with no code change. MLOps makes models reproducible, speeds up releases and catches that decline.

### 6.2 SageMaker Pipelines

**SageMaker Pipelines** is SageMaker's workflow service. You define the ML steps as a **DAG** (directed acyclic graph), which is a set of steps with arrows between them and no loops. A pipeline can be started by hand, on a schedule or by an event, and every run is recorded.

The problem it solves is **reproducible, automated workflows**. It does not make predictions faster.

| Order | Stage | Step type |
|---|---|---|
| 1 | Prepare data | `ProcessingStep` |
| 2 | Train | `TrainingStep` |
| 3 | Evaluate | `ProcessingStep` |
| 4 | Check the metric | `ConditionStep` |
| 5 | Register the version | `ModelStep` |

Compare it with LangGraph: both are graphs with a conditional branch. A LangGraph graph can loop and runs for each message. A pipeline has no loops and runs for each training cycle.

### 6.3 The `ConditionStep` as a quality gate

The **`ConditionStep`** compares a metric with a threshold and picks the next step. For the digit classifier: if test accuracy is at least 95%, register the model, otherwise stop. Without the gate, an automated pipeline could replace a good production model with a weaker one, and nobody would notice until users did.

### 6.4 From the registry to production

1. The pipeline trains, evaluates and registers a new version as `PendingManualApproval`.
2. A reviewer approves it, or an automatic check does.
3. The status change sends an event to **Amazon EventBridge**, AWS's event service.
4. EventBridge starts the deployment, for example in **AWS CodePipeline**, AWS's CI/CD service.
5. The deployment goes to staging first, then to production with a canary.

The trigger is the **change of status in the registry**. The registry does not deploy anything itself. It records the decision, and the automation listening for that decision does the deployment.

There are two gates here. The `ConditionStep` asks "is the model good enough?", and the approval asks "may we release it?"

> **Say it out loud.** A SageMaker pipeline is a DAG of steps: process, train, evaluate, check, register. The condition step stops a weak model from being registered. The version starts as pending. When someone approves it, the status change raises an EventBridge event that starts the CI/CD deployment, to staging first and then production.

**Reread:** [W11D2](../docs/weeks/week-11/day-2-sagemaker-and-mlops-overview.html), "Monitoring and Pipelines" and "MLOps orientation and deploying an LLM agent"

## Part 7: Old names and extra vocabulary

Most SageMaker code and quiz questions were written before the current SDK. Know the job, then both names.

| You may hear | What it is | Current form |
|---|---|---|
| SageMaker | The ML service | Amazon SageMaker AI |
| Estimator, `.fit()` | The SDK class that defines a training job, and the call that starts it | `ModelTrainer`, `.train()` |
| `TensorFlowModel`, `.deploy()`, `Predictor` | Classes for deploying a model and calling it | Model, endpoint configuration and endpoint resources; `ModelBuilder` |
| SageMaker Experiments | Tracks and compares runs | Managed MLflow |
| SageMaker Model Monitor | Compares live traffic with a baseline from the training data and reports drift | Closed to new customers; MLflow, Evidently and CloudWatch alarms do the job |
| `RegisterModel` step | Registers a model in a pipeline | `ModelStep` |

If a question asks which SageMaker feature detects drift and the options offer **Model Monitor**, that is the answer.

A few more terms, one line each:

| Term | Meaning |
|---|---|
| Hyperparameter tuning | Runs many training jobs with different settings and keeps the best |
| Multi-model endpoint | Many models behind one endpoint, sharing its instances to save money |
| Custom container | Your own Docker image, for libraries the AWS images do not include |
| Feature Store | A shared store for the input features models use |
| Inference Recommender | Tests a model on several instance types to help you choose one |

## Quick decision tables

**Scenario to answer**

| If the scenario says... | Think... |
|---|---|
| Train and host our own model, no servers to manage | SageMaker |
| Call a hosted foundation model | Bedrock |
| Web workspace for ML | SageMaker Studio |
| Exploring data, quick tests | Notebook |
| Large, repeatable training | Training job |
| `AccessDenied` on S3 inside a job | Execution role policy |
| Steady traffic, low latency | Real-time endpoint |
| A few requests a day, or unpredictable spikes, at low cost | Serverless inference |
| Millions of records overnight | Batch transform |
| High memory, low CPU | Instance type with more memory |
| Latency rose after a release | CloudWatch endpoint metrics |
| Compare runs and pick the best | Experiment tracking |
| Track versions and approvals | Model Registry |
| Approval required before release | Model Registry approval status |
| Start deployment automatically after validation | Registry status change |
| Release without hurting live traffic | Blue/green or canary |
| Undo a bad release automatically | Auto-rollback on CloudWatch alarms |
| Retrain every week without manual work | Pipeline on a schedule |
| Stop a weak model from being registered | `ConditionStep` |
| Same code, worse predictions over time | Data drift: detect it and retrain |

**Pairs people mix up**

| Pair | The difference |
|---|---|
| Training job / endpoint | A job ends; an endpoint stays up and answers requests |
| Batch transform / serverless | A whole dataset as one job / single live requests |
| Experiment tracking / Model Registry | Compares runs / manages releasable versions |
| Pipeline / CI/CD deployment | Produces and registers a model / releases it |
| `ConditionStep` / approval status | Automatic metric check / release decision |
| Canary / linear | A small share, then the rest / equal steps |
| IAM user / execution role | You / the SageMaker service |

## Self-test

Answer without looking back. The key follows.

### Multiple choice

1. A hospital has trained its own X-ray classifier and wants AWS to run the training machines and the prediction service. Which service fits?
   A. Amazon Bedrock  B. Amazon EventBridge  C. Amazon SageMaker  D. AWS CodePipeline

2. Priya can list the files in an S3 bucket from a laptop, but the training job Priya starts gets `AccessDenied` on the same bucket. What needs changing?
   A. The execution role's S3 permissions  B. The instance type  C. Priya's password  D. The endpoint configuration

3. Which service must the execution role's trust policy name?
   A. `s3.amazonaws.com`  B. `sagemaker.amazonaws.com`  C. `bedrock.amazonaws.com`  D. `ecr.amazonaws.com`

4. A training script finishes without errors, but `model.tar.gz` turns out to be empty. The likely cause is that the script:
   A. Used too few epochs  B. Read from the `train` channel  C. Ran on a CPU  D. Saved the model outside `/opt/ml/model`

5. A notebook experiment worked. The model must now be trained on the full dataset, the same way each time. The next move is to:
   A. Leave the notebook running  B. Run the script as a training job  C. Deploy the notebook  D. Create a serverless endpoint

6. Why export a Keras model as a SavedModel before deploying it to the TensorFlow serving container?
   A. It makes the model more accurate  B. It encrypts the weights  C. It removes the need for S3  D. It is the format TensorFlow Serving loads

7. A checkout page scores every payment for fraud, all day, and must answer within milliseconds. Which option?
   A. Real-time endpoint  B. Batch transform  C. Serverless inference  D. A Studio notebook

8. A mobile game sees no traffic for hours, then sudden bursts nobody can predict. A short delay is acceptable and cost matters most. Which option?
   A. Batch transform  B. A GPU real-time endpoint  C. Serverless inference  D. A training job

9. A retailer recalculates scores for its whole customer list every Sunday night. Nobody waits for the result. Which option costs least?
   A. Real-time endpoint  B. Batch transform  C. A notebook left running  D. Two endpoints behind a canary

10. A serverless endpoint is fast all morning, but the first request after lunch is slow. This is:
    A. Data drift  B. A rollback  C. A failed health check  D. A cold start

11. CloudWatch shows an endpoint at 92% memory and 15% CPU. What do you change?
    A. Move to an instance type with more memory  B. Add CPU cores  C. Retrain with more data  D. Lengthen the timeout

12. Responses take three times as long since this morning's release. Where do you look first?
    A. The training accuracy  B. The size of the dataset  C. The endpoint's metrics in CloudWatch  D. The list of experiments

13. A data scientist tried twelve combinations of learning rate and batch size and cannot say which was best. What was missing?
    A. A model registry  B. Experiment tracking  C. An execution role  D. Auto scaling

14. An auditor asks which model version was live in March, what data trained it and who approved it. Which feature answers that best?
    A. SageMaker Studio  B. Batch transform  C. Auto scaling  D. Model Registry

15. Which set holds the approval statuses of a registered model version?
    A. Draft, Live, Retired  B. PendingManualApproval, Approved, Rejected  C. Blue, Green, Canary  D. Starting, Training, Completed

16. A team sends 10% of traffic to a new version, watches it, then sends the rest. This is:
    A. A canary deployment  B. A linear deployment  C. An all-at-once deployment  D. A batch deployment

17. What makes SageMaker return traffic to the old version automatically during a blue/green deployment?
    A. A data scientist's email  B. A lower training loss  C. A CloudWatch alarm  D. A new dataset in S3

18. A bank retrains its model on the first of every month and wants nobody to run the steps by hand. Which fits best?
    A. A shared notebook  B. A larger training instance  C. A real-time endpoint  D. A SageMaker pipeline on a schedule

19. An automated pipeline must never register a model that scores below 90%. Which step enforces that?
    A. `ProcessingStep`  B. `TrainingStep`  C. `ConditionStep`  D. `ModelStep`

20. A reviewer approves a version and deployment begins without another click. What started it?
    A. The registry status change  B. The end of the training job  C. The notebook closing  D. The endpoint's health check

21. A model's code has not changed in a year, yet its predictions are getting worse because customers behave differently. What is this?
    A. A cold start  B. Data drift  C. Overhead latency  D. A failed deployment

22. Which statement describes MLOps best?
    A. A way to train models without data  B. A type of neural network  C. A replacement for version control  D. DevOps practices applied to the ML lifecycle

### Explain out loud

Aim for 30 to 60 seconds each: definition, example, reason.

1. What is SageMaker, and what does "fully managed" save you from doing?
2. How do you choose between SageMaker and Bedrock?
3. Walk through the ML lifecycle on SageMaker, naming one piece at each stage.
4. What is SageMaker Studio, and how do you set it up?
5. Why does SageMaker need an execution role? Name three things it uses the role for.
6. You can read a bucket but your training job cannot. Explain why, and the fix.
7. How would you lay out the code and the dataset for a SageMaker project?
8. When do you move from a notebook to a training job?
9. Describe what happens from starting a training job to finding the model in S3.
10. Why does deployment need the SavedModel format and a `model.tar.gz`?
11. Compare real-time and serverless endpoints: cost, latency and traffic.
12. When is batch transform the right choice?
13. An endpoint has become slow. What do you check, and what might you change?
14. What is experiment tracking, and how is it different from the Model Registry?
15. What does the Model Registry give you that an S3 folder does not?
16. Explain blue/green deployment and the three ways to shift traffic.
17. A release starts throwing errors. How would you have set it up so that few users notice?
18. What is MLOps, and why can a model get worse when its code has not changed?
19. What is a SageMaker pipeline, and what are its usual steps?
20. Why put a `ConditionStep` before the register step?
21. Describe the path from a newly trained model to production, including what triggers the deployment.

### Answer key (multiple choice)

| # | Answer | Why |
|---|---|---|
| 1 | C | Their own model, with managed training and hosting |
| 2 | A | The job runs as the role, not as the user |
| 3 | B | The SageMaker service has to be allowed to assume the role |
| 4 | D | Only `/opt/ml/model` is packed into the archive |
| 5 | B | Training jobs are repeatable and run at scale |
| 6 | D | TensorFlow Serving loads SavedModel |
| 7 | A | Steady traffic and low latency |
| 8 | C | Scales to zero between bursts, and a cold start is acceptable |
| 9 | B | A large dataset with no live caller needs no endpoint |
| 10 | D | Capacity had scaled down and had to start again |
| 11 | A | Memory is the resource that is short |
| 12 | C | The metrics show what changed |
| 13 | B | It records settings and metrics for every run |
| 14 | D | Versions, lineage and approvals in one catalogue |
| 15 | B | Pending, approved or rejected |
| 16 | A | A small share first, then the rest |
| 17 | C | Auto-rollback reacts to alarms |
| 18 | D | Automated, scheduled and recorded |
| 19 | C | It compares the metric with a threshold |
| 20 | A | The status change raises the event that starts CI/CD |
| 21 | B | Live data has moved away from the training data |
| 22 | D | Version, automate, test, deploy and monitor models |
