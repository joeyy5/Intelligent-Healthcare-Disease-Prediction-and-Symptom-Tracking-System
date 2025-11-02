import random
from typing import Dict, List

class HealthRecommendations:
    def __init__(self):
        self.disease_recommendations = self._initialize_recommendations()
    
    def _initialize_recommendations(self) -> Dict:
        """Initialize disease-specific recommendations"""
        return {
            'Common Cold': {
                'diet': [
                    'Drink plenty of fluids (water, herbal teas, warm soup)',
                    'Consume vitamin C rich foods (citrus fruits, berries)',
                    'Eat light, easily digestible foods',
                    'Avoid dairy products if experiencing congestion'
                ],
                'exercise': [
                    'Light walking for 10-15 minutes',
                    'Gentle stretching exercises',
                    'Deep breathing exercises',
                    'Avoid intense workouts until symptoms improve'
                ],
                'meditation': [
                    'Guided breathing meditation for 10 minutes',
                    'Progressive muscle relaxation',
                    'Mindfulness meditation focusing on healing'
                ],
                'lifestyle': [
                    'Get adequate rest (7-9 hours of sleep)',
                    'Use a humidifier to ease congestion',
                    'Wash hands frequently',
                    'Avoid close contact with others'
                ]
            },
            'Flu': {
                'diet': [
                    'Stay hydrated with water, herbal teas, and electrolyte drinks',
                    'Eat light, nutritious meals (soup, broth, fruits)',
                    'Consume foods rich in zinc and vitamin C',
                    'Avoid alcohol and caffeine'
                ],
                'exercise': [
                    'Rest completely for the first few days',
                    'Light stretching when feeling better',
                    'Gradual return to normal activity',
                    'Avoid strenuous exercise until fully recovered'
                ],
                'meditation': [
                    'Body scan meditation for relaxation',
                    'Guided imagery for healing',
                    'Breathing exercises to reduce stress'
                ],
                'lifestyle': [
                    'Stay home and rest',
                    'Use fever-reducing medications as needed',
                    'Keep room temperature comfortable',
                    'Monitor symptoms closely'
                ]
            },
            'Migraine': {
                'diet': [
                    'Stay hydrated throughout the day',
                    'Eat regular, balanced meals',
                    'Avoid trigger foods (chocolate, cheese, processed meats)',
                    'Limit caffeine intake'
                ],
                'exercise': [
                    'Gentle yoga or stretching',
                    'Light walking in fresh air',
                    'Neck and shoulder exercises',
                    'Avoid high-intensity workouts during episodes'
                ],
                'meditation': [
                    'Mindfulness meditation for pain management',
                    'Progressive muscle relaxation',
                    'Visualization techniques for pain relief',
                    'Breathing exercises for stress reduction'
                ],
                'lifestyle': [
                    'Maintain regular sleep schedule',
                    'Reduce screen time and bright lights',
                    'Use cold compress on head/neck',
                    'Keep a migraine diary to identify triggers'
                ]
            },
            'Hypertension': {
                'diet': [
                    'Reduce sodium intake (less than 2,300mg daily)',
                    'Eat more fruits, vegetables, and whole grains',
                    'Limit processed and fast foods',
                    'Include potassium-rich foods (bananas, spinach)'
                ],
                'exercise': [
                    'Aerobic exercise for 30 minutes daily',
                    'Walking, swimming, or cycling',
                    'Strength training 2-3 times per week',
                    'Start slowly and gradually increase intensity'
                ],
                'meditation': [
                    'Daily meditation for stress management',
                    'Mindfulness-based stress reduction',
                    'Deep breathing exercises',
                    'Progressive muscle relaxation'
                ],
                'lifestyle': [
                    'Maintain healthy weight',
                    'Limit alcohol consumption',
                    'Quit smoking if applicable',
                    'Monitor blood pressure regularly'
                ]
            },
            'Diabetes': {
                'diet': [
                    'Follow a balanced meal plan with consistent timing',
                    'Focus on complex carbohydrates and fiber',
                    'Limit simple sugars and refined carbs',
                    'Include lean proteins and healthy fats'
                ],
                'exercise': [
                    'Regular aerobic exercise (150 minutes/week)',
                    'Strength training 2-3 times per week',
                    'Monitor blood sugar before and after exercise',
                    'Stay hydrated during physical activity'
                ],
                'meditation': [
                    'Stress management meditation',
                    'Mindful eating practices',
                    'Body awareness meditation',
                    'Relaxation techniques for blood sugar control'
                ],
                'lifestyle': [
                    'Monitor blood glucose levels regularly',
                    'Take medications as prescribed',
                    'Regular medical check-ups',
                    'Maintain consistent meal and sleep schedules'
                ]
            },
            'Asthma': {
                'diet': [
                    'Anti-inflammatory foods (fruits, vegetables, fish)',
                    'Foods rich in vitamin D and magnesium',
                    'Avoid known food allergens',
                    'Stay well-hydrated'
                ],
                'exercise': [
                    'Swimming (warm, humid environment)',
                    'Walking or light jogging',
                    'Yoga and breathing exercises',
                    'Always carry rescue inhaler during exercise'
                ],
                'meditation': [
                    'Breathing meditation for lung capacity',
                    'Stress reduction techniques',
                    'Visualization for calm breathing',
                    'Mindfulness for symptom awareness'
                ],
                'lifestyle': [
                    'Identify and avoid asthma triggers',
                    'Keep rescue inhaler accessible',
                    'Use air purifiers at home',
                    'Regular medical monitoring'
                ]
            },
            'Anxiety': {
                'diet': [
                    'Balanced meals with complex carbohydrates',
                    'Foods rich in omega-3 fatty acids',
                    'Limit caffeine and alcohol',
                    'Stay hydrated and avoid skipping meals'
                ],
                'exercise': [
                    'Regular aerobic exercise (30 minutes daily)',
                    'Yoga and tai chi for relaxation',
                    'Walking in nature',
                    'Progressive muscle relaxation exercises'
                ],
                'meditation': [
                    'Daily mindfulness meditation',
                    'Breathing exercises for anxiety relief',
                    'Body scan meditation',
                    'Loving-kindness meditation'
                ],
                'lifestyle': [
                    'Maintain regular sleep schedule',
                    'Limit news and social media consumption',
                    'Practice relaxation techniques',
                    'Seek professional help if needed'
                ]
            },
            'Depression': {
                'diet': [
                    'Balanced diet with whole foods',
                    'Foods rich in omega-3 fatty acids',
                    'Adequate protein and complex carbohydrates',
                    'Limit processed foods and sugar'
                ],
                'exercise': [
                    'Regular physical activity (30 minutes daily)',
                    'Outdoor activities and sunlight exposure',
                    'Group exercise classes for social interaction',
                    'Start with light activities and gradually increase'
                ],
                'meditation': [
                    'Mindfulness-based cognitive therapy',
                    'Loving-kindness meditation',
                    'Gratitude meditation',
                    'Body awareness practices'
                ],
                'lifestyle': [
                    'Maintain regular daily routine',
                    'Stay connected with friends and family',
                    'Engage in enjoyable activities',
                    'Seek professional mental health support'
                ]
            }
        }
    
    def get_recommendations(self, disease: str, severity: int) -> Dict:
        """Get personalized recommendations based on disease and severity"""
        base_recommendations = self.disease_recommendations.get(disease, self._get_general_recommendations())
        
        # Adjust recommendations based on severity
        recommendations = {
            'diet': self._select_recommendations(base_recommendations['diet'], severity),
            'exercise': self._select_recommendations(base_recommendations['exercise'], severity),
            'meditation': self._select_recommendations(base_recommendations['meditation'], severity),
            'lifestyle': self._select_recommendations(base_recommendations['lifestyle'], severity)
        }
        
        # Add severity-specific advice
        if severity >= 8:
            recommendations['emergency'] = [
                'Seek immediate medical attention',
                'Contact emergency services if symptoms worsen',
                'Have someone stay with you',
                'Keep emergency contacts readily available'
            ]
        elif severity >= 6:
            recommendations['urgent'] = [
                'Schedule a doctor appointment within 24-48 hours',
                'Monitor symptoms closely',
                'Rest and avoid strenuous activities',
                'Consider over-the-counter medications if appropriate'
            ]
        
        return recommendations
    
    def _select_recommendations(self, recommendations: List[str], severity: int) -> List[str]:
        """Select appropriate number of recommendations based on severity"""
        if severity >= 8:
            return recommendations[:2]  # Fewer recommendations for high severity
        elif severity >= 6:
            return recommendations[:3]
        else:
            return recommendations[:4]
    
    def _get_general_recommendations(self) -> Dict:
        """Get general health recommendations for unknown diseases"""
        return {
            'diet': [
                'Maintain a balanced diet with fruits and vegetables',
                'Stay hydrated by drinking plenty of water',
                'Limit processed foods and added sugars',
                'Eat regular, consistent meals'
            ],
            'exercise': [
                'Engage in regular physical activity',
                'Start with light exercises and gradually increase',
                'Include both cardiovascular and strength training',
                'Listen to your body and rest when needed'
            ],
            'meditation': [
                'Practice daily mindfulness meditation',
                'Use breathing exercises for stress relief',
                'Try progressive muscle relaxation',
                'Engage in activities that promote mental well-being'
            ],
            'lifestyle': [
                'Maintain regular sleep schedule (7-9 hours)',
                'Manage stress through healthy coping mechanisms',
                'Stay connected with friends and family',
                'Schedule regular medical check-ups'
            ]
        }
    
    def get_exercise_recommendations(self, disease: str, severity: int) -> List[str]:
        """Get specific exercise recommendations"""
        recommendations = self.get_recommendations(disease, severity)
        return recommendations.get('exercise', [])
    
    def get_diet_recommendations(self, disease: str, severity: int) -> List[str]:
        """Get specific diet recommendations"""
        recommendations = self.get_recommendations(disease, severity)
        return recommendations.get('diet', [])
    
    def get_meditation_recommendations(self, disease: str, severity: int) -> List[str]:
        """Get specific meditation recommendations"""
        recommendations = self.get_recommendations(disease, severity)
        return recommendations.get('meditation', [])
