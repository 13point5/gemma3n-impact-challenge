import React, { useState } from "react";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "../components/ui/card";
import { Button } from "../components/ui/button";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import { Textarea } from "../components/ui/textarea";
import { Select } from "../components/ui/select";
import { Checkbox } from "../components/ui/checkbox";
import { Upload, FileText, Download, Loader2 } from "lucide-react";
import { Link, useParams } from "@tanstack/react-router";
import PageBreadcrumb from "../components/PageBreadcrumb";
import { useClassroom } from "../api";

const stateStandards = [
  { id: "RL.5.1", name: "Quote accurately from text" },
  { id: "RL.5.2", name: "Determine theme from details" },
  { id: "RL.5.3", name: "Compare characters and events" },
  { id: "RI.5.1", name: "Quote from informational text" },
  { id: "RI.5.2", name: "Determine main ideas" },
  { id: "RI.5.3", name: "Explain relationships" },
];

export default function CreateTestPage() {
  const params = useParams({ strict: false }) as { id?: string };
  const { data: classroom, isLoading: isLoadingClassroom } = useClassroom(params.id || "");
  const [selectedStandards, setSelectedStandards] = useState<string[]>([]);
  const [isGenerating, setIsGenerating] = useState(false);
  const [testGenerated, setTestGenerated] = useState(false);
  const [formData, setFormData] = useState({
    testName: "",
    difficulty: "",
    sourceText: "",
    curriculumObjectives: "",
    additionalInstructions: "",
    numQuestions: "10",
    questionTypes: {
      multipleChoice: true,
      shortAnswer: false,
      essay: false,
    },
  });

  const handleStandardChange = (standardId: string, checked: boolean) => {
    if (checked) {
      setSelectedStandards([...selectedStandards, standardId]);
    } else {
      setSelectedStandards(selectedStandards.filter((id) => id !== standardId));
    }
  };

  const handleInputChange = (field: string, value: string) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
  };

  const handleQuestionTypeChange = (type: string, checked: boolean) => {
    setFormData((prev) => ({
      ...prev,
      questionTypes: {
        ...prev.questionTypes,
        [type]: checked,
      },
    }));
  };

  const generateTest = () => {
    setIsGenerating(true);
    setTimeout(() => {
      setIsGenerating(false);
      setTestGenerated(true);
    }, 3000);
  };

  const getClassroomLabel = () => {
    if (isLoadingClassroom) return "Loading...";
    if (!classroom) return "Unknown Classroom";
    return classroom.name;
  };

  const breadcrumbItems = [
    {
      label: "Classrooms",
      href: "/",
    },
    {
      label: getClassroomLabel(),
      href: `/classrooms/${params.id}`,
    },
    {
      label: "Create Test",
      isCurrentPage: true,
    },
  ];

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header with Breadcrumbs */}
      <header className="sticky top-0 z-10 border-b bg-white shadow-sm">
        <div className="px-4 py-4">
          <PageBreadcrumb items={breadcrumbItems} />
        </div>
      </header>

      <main className="space-y-6 px-4 py-6">
        {/* Test Configuration and Source Material - Side by Side */}
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          {/* Test Configuration */}
          <Card className="h-[500px]">
            <CardHeader>
              <CardTitle className="text-lg">Test Setup</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label htmlFor="testName" className="text-sm font-medium">
                  Test Name
                </Label>
                <Input
                  id="testName"
                  placeholder="Reading Comprehension - Week 5"
                  className="mt-1"
                  value={formData.testName}
                  onChange={(e) =>
                    handleInputChange("testName", e.target.value)
                  }
                />
              </div>

              <div>
                <Label htmlFor="difficulty" className="text-sm font-medium">
                  Difficulty Level
                </Label>
                <Select
                  value={formData.difficulty}
                  onValueChange={(value) =>
                    handleInputChange("difficulty", value)
                  }
                  className="mt-1"
                  placeholder="Select difficulty"
                >
                  <option value="below">Below Grade Level</option>
                  <option value="at">At Grade Level</option>
                  <option value="above">Above Grade Level</option>
                </Select>
              </div>

              <div>
                <Label className="text-sm font-medium">
                  Number of Questions
                </Label>
                <Select
                  value={formData.numQuestions}
                  onValueChange={(value) =>
                    handleInputChange("numQuestions", value)
                  }
                  className="mt-1"
                  placeholder="10 questions"
                >
                  <option value="5">5 questions</option>
                  <option value="10">10 questions</option>
                  <option value="15">15 questions</option>
                  <option value="20">20 questions</option>
                </Select>
              </div>

              <div>
                <Label className="mb-3 block text-sm font-medium">
                  Question Types
                </Label>
                <div className="space-y-3">
                  <div className="flex items-center space-x-2">
                    <Checkbox
                      id="multiple-choice"
                      checked={formData.questionTypes.multipleChoice}
                      onCheckedChange={(checked) =>
                        handleQuestionTypeChange("multipleChoice", checked)
                      }
                    />
                    <Label htmlFor="multiple-choice" className="text-sm">
                      Multiple Choice
                    </Label>
                  </div>
                  <div className="flex items-center space-x-2">
                    <Checkbox
                      id="short-answer"
                      checked={formData.questionTypes.shortAnswer}
                      onCheckedChange={(checked) =>
                        handleQuestionTypeChange("shortAnswer", checked)
                      }
                    />
                    <Label htmlFor="short-answer" className="text-sm">
                      Short Answer
                    </Label>
                  </div>
                  <div className="flex items-center space-x-2">
                    <Checkbox
                      id="essay"
                      checked={formData.questionTypes.essay}
                      onCheckedChange={(checked) =>
                        handleQuestionTypeChange("essay", checked)
                      }
                    />
                    <Label htmlFor="essay" className="text-sm">
                      Essay Questions
                    </Label>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Source Material */}
          <Card className="h-[500px]">
            <CardHeader>
              <CardTitle className="text-lg">Source Material</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label htmlFor="sourceText" className="text-sm font-medium">
                  Reading Passage
                </Label>
                <Textarea
                  id="sourceText"
                  placeholder="Paste the reading passage here..."
                  className="mt-1 min-h-32"
                  value={formData.sourceText}
                  onChange={(e) =>
                    handleInputChange("sourceText", e.target.value)
                  }
                />
              </div>

              <div className="rounded-lg border-2 border-dashed border-gray-300 p-6 text-center">
                <Upload className="mx-auto mb-2 h-8 w-8 text-gray-400" />
                <Button variant="outline" size="sm">
                  Upload Files
                </Button>
                <p className="mt-2 text-xs text-gray-500">PDF, DOC, JPG, PNG</p>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Standards Selection and Curriculum Objectives - Side by Side */}
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          {/* Standards Selection */}
          <Card className="h-[500px]">
            <CardHeader>
              <CardTitle className="text-lg">State Standards</CardTitle>
              <CardDescription>Select standards to assess</CardDescription>
            </CardHeader>
            <CardContent className="h-[400px] overflow-y-auto">
              <div className="space-y-3">
                {stateStandards.map((standard) => (
                  <div
                    key={standard.id}
                    className="flex items-start space-x-3 rounded-lg border p-3"
                  >
                    <Checkbox
                      id={standard.id}
                      checked={selectedStandards.includes(standard.id)}
                      onCheckedChange={(checked) =>
                        handleStandardChange(standard.id, checked)
                      }
                    />
                    <div className="flex-1">
                      <Label
                        htmlFor={standard.id}
                        className="text-sm font-medium"
                      >
                        {standard.id}
                      </Label>
                      <p className="mt-1 text-xs text-gray-600">
                        {standard.name}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Curriculum Learning Objectives */}
          <Card className="h-[500px]">
            <CardHeader>
              <CardTitle className="text-lg">
                Curriculum Learning Objectives
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label
                  htmlFor="curriculumObjectives"
                  className="text-sm font-medium"
                >
                  Learning Objectives
                </Label>
                <Textarea
                  id="curriculumObjectives"
                  placeholder="Paste learning objectives here..."
                  className="mt-1 min-h-32"
                  value={formData.curriculumObjectives}
                  onChange={(e) =>
                    handleInputChange("curriculumObjectives", e.target.value)
                  }
                />
              </div>

              <div className="rounded-lg border-2 border-dashed border-gray-300 p-6 text-center">
                <Upload className="mx-auto mb-2 h-8 w-8 text-gray-400" />
                <Button variant="outline" size="sm">
                  Upload Files
                </Button>
                <p className="mt-2 text-xs text-gray-500">PDF, DOC, JPG, PNG</p>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Additional Instructions */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Additional Instructions</CardTitle>
            <CardDescription>
              Provide any specific instructions or context for test generation
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Textarea
              id="additionalInstructions"
              placeholder="Enter any specific instructions, focus areas, or context you'd like the AI to consider when generating this test..."
              className="mt-1 min-h-24"
              value={formData.additionalInstructions}
              onChange={(e) =>
                handleInputChange("additionalInstructions", e.target.value)
              }
            />
          </CardContent>
        </Card>

        {/* Generate Button */}
        <div className="space-y-4">
          <Button
            onClick={generateTest}
            className="h-12 w-full"
            disabled={selectedStandards.length === 0 || isGenerating}
          >
            {isGenerating ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                Generating Test...
              </>
            ) : (
              <>
                <FileText className="mr-2 h-4 w-4" />
                Generate Test
              </>
            )}
          </Button>

          {testGenerated && (
            <Card className="border-green-200 bg-green-50">
              <CardContent className="p-4">
                <div className="space-y-3 text-center">
                  <div className="text-green-800">
                    <FileText className="mx-auto mb-2 h-8 w-8" />
                    <p className="font-medium">Test Generated Successfully!</p>
                    <p className="text-sm">
                      12 questions created based on selected standards
                    </p>
                  </div>

                  <div className="space-y-2">
                    <Button variant="outline" className="w-full bg-white">
                      <Download className="mr-2 h-4 w-4" />
                      Download PDF
                    </Button>
                    <Link to="/">
                      <Button variant="outline" className="w-full bg-white">
                        Back to Classrooms
                      </Button>
                    </Link>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}
        </div>
      </main>
    </div>
  );
}
