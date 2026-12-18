package com.huanphan.ferderatedsystem;

import org.springframework.stereotype.Component;
import org.springframework.core.env.Environment;
import java.nio.file.*;

/** The batch controller uses the existing HTTP admission/resume API and disk-backed evidence. */
@Component
public class FuzzyResearchWorkflow {
    private final Environment env;
    public FuzzyResearchWorkflow(Environment env) {this.env=env;}
    public int run() throws Exception {
        Path root=Path.of(env.getProperty("minifls.launch.workspace","")).toAbsolutePath();
        String python=root.resolve(".venv/Scripts/python.exe").toString();
        String script=switch(env.getProperty("minifls.launch.method","none")) {
            case "controlled-fuzzy-ablation" -> "controlled_fuzzy_ablation.py";
            case "fuzzy-robustness-final" -> "final_robustness_workflow.py";
            default -> "fuzzy_uncertainty_workflow.py";
        };
        var process=new ProcessBuilder(python,"-u",root.resolve("scripts/"+script).toString())
                .directory(root.toFile()).inheritIO().start();
        return process.waitFor();
    }
}
