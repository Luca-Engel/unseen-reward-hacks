# Reading list

PDFs are kept locally and are not tracked. File names start with the arXiv ID.

## Start here

- [2511.18397](https://arxiv.org/abs/2511.18397) MacDiarmid et al., Natural Emergent Misalignment from Reward Hacking in
  Production RL. **Source of the claim.** Read Sections 1, 2, 4.3 and 6.2.
- [2606.07612](https://arxiv.org/abs/2606.07612) Gupta et al., Anthropomorphic Misalignment Research Needs Stronger
  Evidence. **Evidence framework.** Read Sections 3.3 and 4.1 and Appendix B.
- [Blog post](https://www.lesswrong.com/posts/R5MdWGKsuvdPwGFBG/steering-rl-training-benchmarking-interventions-against)
  Wong, Engels and Nanda, Steering RL Training. **Source of the models.** Read Setup, Metrics, Ground Truth Monitor and
  the appendix on alternative loopholes.
- [2510.20270](https://arxiv.org/abs/2510.20270) Zhong et al., ImpossibleBench. Tests that contradict the
  task. An idea for a further cheat, not used here.

## Contrary or mixed evidence

- [2611.09828](https://arxiv.org/abs/2611.09828) Wong et al., Designing Effective Monitor-Based Interventions. Models learn
  to evade monitors. Read Section 3.1 and Appendix J.
- [2609.39533](https://arxiv.org/abs/2609.39533) CATCH. A monitor's protection wears off during training.
- [2503.11926](https://arxiv.org/abs/2503.11926) Baker et al., Monitoring Reasoning Models for Misbehavior. Penalties on
  reasoning can teach models to hide cheating.
- [2601.23086](https://arxiv.org/abs/2601.23086) Chain-of-thought obfuscation can generalise to unseen tasks.
- [2612.04874](https://arxiv.org/abs/2612.04874) TMin. A general anti-cheating judge kept hacking low on separate
  benchmarks, while stricter tests stopped only some hacks. Read Takeaways 4 and 5.

## Related method

- [2604.01476](https://arxiv.org/abs/2604.01476) Wu and Tang, From Rebound to Remedy. Another penalty method, also tested
  on Qwen3-4B.
