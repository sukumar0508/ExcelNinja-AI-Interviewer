from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from datetime import datetime
from typing import Dict, List, Any
import io
import json

class InterviewReportGenerator:
    """
    Enhanced report generator for AI Excel Interview
    Creates professional, comprehensive reports
    """
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._create_custom_styles()
    
    def _create_custom_styles(self):
        """Create custom paragraph styles"""
        
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue,
            fontName='Helvetica-Bold'
        )
        
        self.heading_style = ParagraphStyle(
            'CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=12,
            spaceBefore=20,
            textColor=colors.darkblue,
            fontName='Helvetica-Bold'
        )
        
        self.subheading_style = ParagraphStyle(
            'CustomSubHeading',
            parent=self.styles['Heading3'],
            fontSize=14,
            spaceAfter=10,
            spaceBefore=15,
            textColor=colors.darkgreen,
            fontName='Helvetica-Bold'
        )
        
        self.body_style = ParagraphStyle(
            'CustomBody',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=8,
            alignment=TA_JUSTIFY,
            fontName='Helvetica'
        )
        
        self.highlight_style = ParagraphStyle(
            'HighlightStyle',
            parent=self.body_style,
            fontSize=12,
            textColor=colors.darkblue,
            fontName='Helvetica-Bold',
            backColor=colors.lightblue,
            borderColor=colors.blue,
            borderWidth=1,
            borderPadding=8
        )
    
    def generate_comprehensive_report(self, 
                                    candidate_info: Dict, 
                                    interview_data: List[Dict], 
                                    scores: List[int],
                                    ai_assessment: str) -> bytes:
        """Generate complete interview report as PDF"""
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer, 
            pagesize=A4, 
            topMargin=0.5*inch, 
            bottomMargin=0.5*inch,
            leftMargin=0.75*inch,
            rightMargin=0.75*inch
        )
        
        content = []
        
        # Build report sections
        content.extend(self._build_header_section(candidate_info))
        content.extend(self._build_summary_section(candidate_info, scores))
        content.extend(self._build_performance_analysis(interview_data, scores))
        content.extend(self._build_detailed_questions_section(interview_data))
        content.extend(self._build_ai_assessment_section(ai_assessment))
        content.extend(self._build_recommendations_section(scores, candidate_info))
        content.extend(self._build_footer_section(candidate_info))
        
        # Build PDF
        try:
            doc.build(content)
            buffer.seek(0)
            return buffer.getvalue()
        except Exception as e:
            print(f"PDF generation error: {e}")
            return self._generate_fallback_report(candidate_info, scores)
    
    def _build_header_section(self, candidate_info: Dict) -> List:
        """Build report header"""
        content = []
        
        # Main title
        content.append(Paragraph("AI EXCEL INTERVIEW REPORT", self.title_style))
        content.append(Spacer(1, 20))
        
        # Report metadata
        report_date = datetime.now().strftime("%B %d, %Y at %I:%M %p")
        content.append(Paragraph(f"<b>Report Generated:</b> {report_date}", self.body_style))
        content.append(Spacer(1, 20))
        
        # Candidate information table
        candidate_data = [
            ['Candidate Name:', candidate_info.get('name', 'Not Provided')],
            ['Email Address:', candidate_info.get('email', 'Not Provided')],
            ['Excel Skill Level:', candidate_info.get('skill_level', 'Not Specified')],
            ['Years of Experience:', f"{candidate_info.get('experience', 0)} years"],
            ['Interview Type:', 'AI-Powered Technical Assessment']
        ]
        
        candidate_table = Table(candidate_data, colWidths=[2.5*inch, 4*inch])
        candidate_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        
        content.append(candidate_table)
        content.append(Spacer(1, 30))
        
        return content
    
    def _build_summary_section(self, candidate_info: Dict, scores: List[int]) -> List:
        """Build performance summary section"""
        content = []
        
        content.append(Paragraph("PERFORMANCE SUMMARY", self.heading_style))
        
        if not scores:
            content.append(Paragraph("No questions were completed during the interview.", self.body_style))
            return content
        
        # Calculate metrics
        total_score = sum(scores)
        max_possible = len(scores) * 10
        percentage = (total_score / max_possible * 100) if max_possible > 0 else 0
        avg_score = sum(scores) / len(scores)
        
        # Summary metrics table
        summary_data = [
            ['Metric', 'Value', 'Details'],
            ['Questions Completed', str(len(scores)), 'Total questions answered'],
            ['Total Points Earned', f"{total_score}", f"Out of {max_possible} possible points"],
            ['Success Percentage', f"{percentage:.1f}%", self._get_performance_category(percentage)],
            ['Average Score per Question', f"{avg_score:.1f}/10", self._get_score_interpretation(avg_score)],
            ['Highest Individual Score', f"{max(scores)}/10", 'Best single question performance'],
            ['Lowest Individual Score', f"{min(scores)}/10", 'Area needing most improvement']
        ]
        
        summary_table = Table(summary_data, colWidths=[2.5*inch, 1.5*inch, 2.5*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ]))
        
        content.append(summary_table)
        content.append(Spacer(1, 20))
        
        # Performance highlight
        highlight_text = f"Overall Assessment: {self._get_performance_category(percentage)} with {percentage:.1f}% success rate"
        content.append(Paragraph(highlight_text, self.highlight_style))
        content.append(Spacer(1, 20))
        
        return content
    
    def _build_performance_analysis(self, interview_data: List[Dict], scores: List[int]) -> List:
        """Build detailed performance analysis"""
        content = []
        
        content.append(Paragraph("DETAILED PERFORMANCE ANALYSIS", self.heading_style))
        
        if not interview_data:
            content.append(Paragraph("No interview data available for analysis.", self.body_style))
            return content
        
        # Category performance analysis
        category_performance = {}
        for i, item in enumerate(interview_data):
            if i < len(scores):
                category = item['question'].get('category', 'General')
                if category not in category_performance:
                    category_performance[category] = []
                category_performance[category].append(scores[i])
        
        if category_performance:
            content.append(Paragraph("Performance by Category:", self.subheading_style))
            
            category_data = [['Category', 'Questions', 'Avg Score', 'Performance Level']]
            
            for category, category_scores in category_performance.items():
                avg_score = sum(category_scores) / len(category_scores)
                category_data.append([
                    category,
                    str(len(category_scores)),
                    f"{avg_score:.1f}/10",
                    self._get_performance_category((avg_score/10)*100)
                ])
            
            category_table = Table(category_data, colWidths=[2*inch, 1*inch, 1.5*inch, 2*inch])
            category_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.darkgreen),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BACKGROUND', (0, 1), (-1, -1), colors.lightgreen),
            ]))
            
            content.append(category_table)
            content.append(Spacer(1, 20))
        
        return content
    
    def _build_detailed_questions_section(self, interview_data: List[Dict]) -> List:
        """Build question-by-question analysis"""
        content = []
        
        content.append(PageBreak())
        content.append(Paragraph("QUESTION-BY-QUESTION ANALYSIS", self.heading_style))
        
        for i, item in enumerate(interview_data, 1):
            question = item['question']
            answer = item['answer']
            evaluation = item['evaluation']
            
            content.append(Paragraph(f"Question {i}", self.subheading_style))
            
            # Question details
            content.append(Paragraph(f"<b>Category:</b> {question.get('category', 'General')}", self.body_style))
            content.append(Paragraph(f"<b>Level:</b> {question.get('level', 'Unknown')}", self.body_style))
            content.append(Paragraph(f"<b>Question:</b> {question.get('question', 'Question text not available')}", self.body_style))
            
            # Answer and scoring
            content.append(Paragraph(f"<b>Your Answer:</b> {answer[:300]}{'...' if len(answer) > 300 else ''}", self.body_style))
            content.append(Paragraph(f"<b>Score:</b> {evaluation.get('score', 0)}/10", self.body_style))
            content.append(Paragraph(f"<b>Feedback:</b> {evaluation.get('feedback', 'No feedback available')}", self.body_style))
            
            if 'strengths' in evaluation:
                content.append(Paragraph(f"<b>Strengths:</b> {evaluation['strengths']}", self.body_style))
            if 'improvements' in evaluation:
                content.append(Paragraph(f"<b>Areas for Improvement:</b> {evaluation['improvements']}", self.body_style))
            
            content.append(Spacer(1, 15))
            
            # Add page break every 3 questions to avoid cramming
            if i % 3 == 0 and i < len(interview_data):
                content.append(PageBreak())
        
        return content
    
    def _build_ai_assessment_section(self, ai_assessment: str) -> List:
        """Build AI assessment section"""
        content = []
        
        content.append(PageBreak())
        content.append(Paragraph("AI INTERVIEWER ASSESSMENT", self.heading_style))
        
        # Split assessment into paragraphs for better readability
        if ai_assessment:
            paragraphs = ai_assessment.split('\n\n')
            for para in paragraphs:
                if para.strip():
                    content.append(Paragraph(para.strip(), self.body_style))
                    content.append(Spacer(1, 10))
        else:
            content.append(Paragraph("AI assessment not available.", self.body_style))
        
        return content
    
    def _build_recommendations_section(self, scores: List[int], candidate_info: Dict) -> List:
        """Build recommendations section"""
        content = []
        
        content.append(Paragraph("RECOMMENDATIONS", self.heading_style))
        
        if not scores:
            content.append(Paragraph("Cannot provide recommendations without completed questions.", self.body_style))
            return content
        
        percentage = (sum(scores) / (len(scores) * 10) * 100) if scores else 0
        
        # Generate recommendations based on performance
        recommendations = self._generate_recommendations(percentage, candidate_info)
        
        for rec in recommendations:
            content.append(Paragraph(f"• {rec}", self.body_style))
            content.append(Spacer(1, 5))
        
        return content
    
    def _build_footer_section(self, candidate_info: Dict) -> List:
        """Build report footer"""
        content = []
        
        content.append(Spacer(1, 30))
        content.append(Paragraph("_" * 80, self.body_style))
        content.append(Spacer(1, 10))
        
        footer_text = f"""
        This report was generated by the AI Excel Interviewer system on {datetime.now().strftime('%B %d, %Y')}.
        
        Report ID: EXL-{datetime.now().strftime('%Y%m%d')}-{candidate_info.get('name', 'UNKNOWN').replace(' ', '').upper()[:6]}
        
        For questions about this assessment, please contact your interviewer or HR representative.
        """
        
        content.append(Paragraph(footer_text, self.body_style))
        
        return content
    
    def _get_performance_category(self, percentage: float) -> str:
        """Categorize performance based on percentage"""
        if percentage >= 90:
            return "Exceptional"
        elif percentage >= 80:
            return "Excellent" 
        elif percentage >= 70:
            return "Good"
        elif percentage >= 60:
            return "Satisfactory"
        elif percentage >= 50:
            return "Needs Improvement"
        else:
            return "Requires Significant Development"
    
    def _get_score_interpretation(self, avg_score: float) -> str:
        """Interpret average score"""
        if avg_score >= 9:
            return "Outstanding knowledge"
        elif avg_score >= 8:
            return "Strong competency"
        elif avg_score >= 7:
            return "Good understanding"
        elif avg_score >= 6:
            return "Adequate knowledge"
        elif avg_score >= 5:
            return "Basic understanding"
        else:
            return "Needs development"
    
    def _generate_recommendations(self, percentage: float, candidate_info: Dict) -> List[str]:
        """Generate specific recommendations based on performance"""
        recommendations = []
        
        skill_level = candidate_info.get('skill_level', 'Basic')
        
        if percentage >= 85:
            recommendations.extend([
                "Excellent Excel skills demonstrated. Consider pursuing advanced certifications.",
                "Well-suited for roles requiring expert-level Excel proficiency.",
                "Could mentor others and lead Excel training initiatives."
            ])
        elif percentage >= 70:
            recommendations.extend([
                "Strong Excel foundation with room for growth in advanced features.",
                "Consider targeted training in areas with lower scores.",
                "Good candidate for roles requiring intermediate to advanced Excel skills."
            ])
        elif percentage >= 55:
            recommendations.extend([
                "Basic to intermediate Excel skills present.",
                "Recommend focused training on weak areas identified in this assessment.",
                "Additional practice with real-world Excel scenarios would be beneficial."
            ])
        else:
            recommendations.extend([
                "Excel skills require significant development.",
                "Strongly recommend comprehensive Excel training program.",
                "Consider starting with fundamental Excel courses before advanced topics."
            ])
        
        # Add skill-level specific recommendations
        if skill_level == 'Basic':
            recommendations.append("Focus on mastering basic formulas, formatting, and data entry techniques.")
        elif skill_level == 'Intermediate':
            recommendations.append("Work on advanced formulas, pivot tables, and data analysis features.")
        else:  # Advanced
            recommendations.append("Explore VBA programming, advanced analytics, and automation features.")
        
        return recommendations
    
    def _generate_fallback_report(self, candidate_info: Dict, scores: List[int]) -> bytes:
        """Generate simple text-based report if PDF fails"""
        
        report_text = f"""
EXCEL INTERVIEW REPORT
=====================

Candidate: {candidate_info.get('name', 'Unknown')}
Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}
Skill Level: {candidate_info.get('skill_level', 'Unknown')}

PERFORMANCE SUMMARY:
- Questions Answered: {len(scores)}
- Total Score: {sum(scores)}/{len(scores)*10 if scores else 0}
- Average Score: {sum(scores)/len(scores):.1f}/10 if scores else 0
- Success Rate: {sum(scores)/(len(scores)*10)*100:.1f}% if scores else 0

ASSESSMENT:
{self._get_performance_category(sum(scores)/(len(scores)*10)*100 if scores else 0)} performance level demonstrated.

Generated by AI Excel Interviewer System
        """.strip()
        
        return report_text.encode('utf-8')